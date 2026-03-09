from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg

from .models import (
    User, Course, Material, Announcement, Grade,
    Discussion, ParentStudent, Message, PracticeQuestion,
    PracticeAttempt, AIDoubtQuery, Quiz, QuizQuestion,
    QuizAttempt, Notification, SiteSettings
)
from .forms import (
    RegisterForm, CourseForm, MaterialForm, AnnouncementForm,
    GradeForm, DiscussionForm, MessageForm, PracticeQuestionForm,
    ParentStudentForm, AIDoubtForm, QuizForm, QuizQuestionForm,
    SiteSettingsForm
)


# ─── AUTH VIEWS ──────────────────────────────────────────────

def home(request):
    return render(request, 'home.html')


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! You have been auto-enrolled in your class courses.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


# ─── DASHBOARD ───────────────────────────────────────────────

@login_required
def dashboard(request):
    user = request.user
    context = {
        'user': user,
        'unread_notifs': Notification.objects.filter(user=user, is_read=False).count(),
    }

    if user.role == 'teacher':
        context['courses'] = Course.objects.filter(teacher=user)
        context['total_students'] = User.objects.filter(
            role='student', courses_enrolled__teacher=user
        ).distinct().count()
        context['unread_messages'] = Message.objects.filter(receiver=user, is_read=False).count()
        context['active_quizzes'] = Quiz.objects.filter(created_by=user, is_active=True).count()
        return render(request, 'teacher/dashboard.html', context)

    elif user.role == 'student':
        context['courses'] = user.courses_enrolled.all()
        context['recent_grades'] = Grade.objects.filter(student=user).order_by('-date')[:5]
        context['announcements'] = Announcement.objects.filter(course__in=user.courses_enrolled.all())[:5]
        context['unread_messages'] = Message.objects.filter(receiver=user, is_read=False).count()
        context['active_quizzes'] = Quiz.objects.filter(
            course__in=user.courses_enrolled.all(), is_active=True
        ).exclude(attempts__student=user)
        context['notifications'] = Notification.objects.filter(user=user, is_read=False)[:5]
        return render(request, 'student/dashboard.html', context)

    elif user.role == 'parent':
        children_links = ParentStudent.objects.filter(parent=user)
        children = [link.student for link in children_links]
        context['children'] = children
        context['unread_messages'] = Message.objects.filter(receiver=user, is_read=False).count()
        return render(request, 'parent/dashboard.html', context)

    return redirect('home')


# ─── NOTIFICATIONS ───────────────────────────────────────────

@login_required
def notifications_view(request):
    notifs = Notification.objects.filter(user=request.user)
    return render(request, 'notifications.html', {'notifications': notifs})


@login_required
def mark_notification_read(request, notif_id):
    notif = get_object_or_404(Notification, id=notif_id, user=request.user)
    notif.is_read = True
    notif.save()
    if notif.link:
        return redirect(notif.link)
    return redirect('notifications')


@login_required
def mark_all_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, 'All notifications marked as read.')
    return redirect('notifications')


# ─── SETTINGS ────────────────────────────────────────────────

@login_required
def site_settings_view(request):
    if not request.user.is_superuser:
        messages.error(request, 'Only admin can access settings.')
        return redirect('dashboard')
    settings_obj = SiteSettings.get_settings()
    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Settings updated successfully! Gemini API key saved.')
            return redirect('site_settings')
    else:
        form = SiteSettingsForm(instance=settings_obj)
    return render(request, 'settings.html', {'form': form})


# ─── TEACHER VIEWS ───────────────────────────────────────────

@login_required
def teacher_create_course(request):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.save()
            # Auto-assign students of same class level
            students = User.objects.filter(role='student', class_level=course.class_level)
            course.students.set(students)
            messages.success(request, f'Course created! {students.count()} students auto-enrolled from Class {course.class_level}.')
            return redirect('dashboard')
    else:
        form = CourseForm()
    return render(request, 'teacher/create_course.html', {'form': form})


@login_required
def teacher_course_detail(request, course_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    materials = course.materials.all()
    announcements = course.announcements.all()
    grades = course.grades.all()
    students = course.students.all()
    quizzes = course.quizzes.all()
    return render(request, 'teacher/course_detail.html', {
        'course': course,
        'materials': materials,
        'announcements': announcements,
        'grades': grades,
        'students': students,
        'quizzes': quizzes,
    })


@login_required
def teacher_add_student(request, course_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        student_username = request.POST.get('student_username', '').strip()
        try:
            student = User.objects.get(username=student_username, role='student')
            course.students.add(student)
            messages.success(request, f'{student.get_full_name()} added to {course.name}.')
        except User.DoesNotExist:
            messages.error(request, 'Student not found.')
    return redirect('teacher_course_detail', course_id=course_id)


@login_required
def teacher_upload_material(request, course_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.course = course
            material.uploaded_by = request.user
            material.save()
            # Notify students
            for student in course.students.all():
                Notification.objects.create(
                    user=student,
                    title=f'New Material: {material.title}',
                    message=f'New {material.get_material_type_display()} uploaded in {course.name}.',
                    link=f'/student/course/{course.id}/'
                )
            messages.success(request, 'Material uploaded and students notified!')
            return redirect('teacher_course_detail', course_id=course_id)
    else:
        form = MaterialForm()
    return render(request, 'teacher/upload_material.html', {'form': form, 'course': course})


@login_required
def teacher_add_announcement(request, course_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.course = course
            announcement.created_by = request.user
            announcement.save()
            # Notify students
            for student in course.students.all():
                Notification.objects.create(
                    user=student,
                    title=f'Announcement: {announcement.title}',
                    message=announcement.content[:100],
                    link=f'/student/course/{course.id}/'
                )
            messages.success(request, 'Announcement posted and students notified!')
            return redirect('teacher_course_detail', course_id=course_id)
    else:
        form = AnnouncementForm()
    return render(request, 'teacher/add_announcement.html', {'form': form, 'course': course})


@login_required
def teacher_add_grade(request, course_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        form = GradeForm(request.POST, course=course)
        if form.is_valid():
            grade = form.save(commit=False)
            grade.course = course
            grade.save()
            # Notify student
            Notification.objects.create(
                user=grade.student,
                title=f'Grade Published: {grade.title}',
                message=f'You scored {grade.marks_obtained}/{grade.total_marks} in {course.name}.',
                link=f'/student/course/{course.id}/'
            )
            messages.success(request, 'Grade added and student notified!')
            return redirect('teacher_course_detail', course_id=course_id)
    else:
        form = GradeForm(course=course)
    return render(request, 'teacher/add_grade.html', {'form': form, 'course': course})


@login_required
def teacher_add_practice(request, course_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        form = PracticeQuestionForm(request.POST)
        if form.is_valid():
            q = form.save(commit=False)
            q.course = course
            q.created_by = request.user
            q.save()
            messages.success(request, 'Practice question added!')
            return redirect('teacher_course_detail', course_id=course_id)
    else:
        form = PracticeQuestionForm()
    return render(request, 'teacher/add_practice.html', {'form': form, 'course': course})


# ─── QUIZ (TEACHER) ─────────────────────────────────────────

@login_required
def teacher_create_quiz(request, course_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.course = course
            quiz.created_by = request.user
            quiz.save()
            messages.success(request, 'Quiz created! Add questions now.')
            return redirect('teacher_quiz_detail', quiz_id=quiz.id)
    else:
        form = QuizForm()
    return render(request, 'teacher/create_quiz.html', {'form': form, 'course': course})


@login_required
def teacher_quiz_detail(request, quiz_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    questions = quiz.quiz_questions.all()
    attempts = quiz.attempts.all().select_related('student')
    return render(request, 'teacher/quiz_detail.html', {
        'quiz': quiz, 'questions': questions, 'attempts': attempts
    })


@login_required
def teacher_add_quiz_question(request, quiz_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    if request.method == 'POST':
        form = QuizQuestionForm(request.POST)
        if form.is_valid():
            q = form.save(commit=False)
            q.quiz = quiz
            q.save()
            messages.success(request, 'Question added!')
            return redirect('teacher_quiz_detail', quiz_id=quiz.id)
    else:
        form = QuizQuestionForm()
    return render(request, 'teacher/add_quiz_question.html', {'form': form, 'quiz': quiz})


@login_required
def teacher_toggle_quiz(request, quiz_id):
    if request.user.role != 'teacher':
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    quiz.is_active = not quiz.is_active
    quiz.save()
    if quiz.is_active:
        # Notify all students and create announcement
        Announcement.objects.create(
            title=f'Quiz Available: {quiz.title}',
            content=f'A new quiz "{quiz.title}" is now available in {quiz.course.name}. '
                    f'It has {quiz.question_count()} questions with a time limit of {quiz.time_limit_minutes} minutes. Go attempt it now!',
            announcement_type='quiz',
            course=quiz.course,
            created_by=request.user
        )
        for student in quiz.course.students.all():
            Notification.objects.create(
                user=student,
                title=f'New Quiz: {quiz.title}',
                message=f'Quiz available in {quiz.course.name}. {quiz.question_count()} questions, {quiz.time_limit_minutes} min.',
                link=f'/student/quiz/{quiz.id}/'
            )
        messages.success(request, 'Quiz activated! Students have been notified.')
    else:
        messages.info(request, 'Quiz deactivated.')
    return redirect('teacher_quiz_detail', quiz_id=quiz.id)


# ─── STUDENT VIEWS ───────────────────────────────────────────

@login_required
def student_course_detail(request, course_id):
    if request.user.role != 'student':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, students=request.user)
    materials = course.materials.all()
    announcements = course.announcements.all()
    grades = Grade.objects.filter(course=course, student=request.user)
    active_quizzes = course.quizzes.filter(is_active=True).exclude(attempts__student=request.user)
    return render(request, 'student/course_detail.html', {
        'course': course,
        'materials': materials,
        'announcements': announcements,
        'grades': grades,
        'active_quizzes': active_quizzes,
    })


@login_required
def student_discussion(request, course_id):
    if request.user.role not in ['student', 'teacher']:
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id)
    discussions = course.discussions.all()
    if request.method == 'POST':
        form = DiscussionForm(request.POST)
        if form.is_valid():
            disc = form.save(commit=False)
            disc.course = course
            disc.author = request.user
            disc.save()
            return redirect('student_discussion', course_id=course_id)
    else:
        form = DiscussionForm()
    return render(request, 'student/discussion.html', {
        'course': course, 'discussions': discussions, 'form': form
    })


@login_required
def student_practice(request, course_id):
    if request.user.role != 'student':
        return redirect('dashboard')
    course = get_object_or_404(Course, id=course_id, students=request.user)
    questions = course.practice_questions.all()

    if request.method == 'POST':
        score = 0
        total = questions.count()
        for q in questions:
            answer = request.POST.get(f'question_{q.id}')
            if answer == q.correct_answer:
                score += 1
        PracticeAttempt.objects.create(
            student=request.user, course=course, score=score, total=total
        )
        messages.success(request, f'You scored {score}/{total}!')
        return render(request, 'student/practice_result.html', {
            'course': course, 'score': score, 'total': total
        })

    return render(request, 'student/practice.html', {
        'course': course, 'questions': questions
    })


# ─── QUIZ (STUDENT) ─────────────────────────────────────────

@login_required
def student_take_quiz(request, quiz_id):
    if request.user.role != 'student':
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id, is_active=True)
    if not quiz.course.students.filter(id=request.user.id).exists():
        messages.error(request, 'You are not enrolled in this course.')
        return redirect('dashboard')
    if QuizAttempt.objects.filter(student=request.user, quiz=quiz).exists():
        messages.info(request, 'You have already attempted this quiz.')
        return redirect('student_quiz_result', quiz_id=quiz.id)

    questions = quiz.quiz_questions.all()

    if request.method == 'POST':
        score = 0
        total_marks = 0
        for q in questions:
            total_marks += q.marks
            answer = request.POST.get(f'question_{q.id}')
            if answer == q.correct_answer:
                score += q.marks
        QuizAttempt.objects.create(
            student=request.user, quiz=quiz, score=score, total_marks=total_marks
        )
        messages.success(request, f'Quiz submitted! You scored {score}/{total_marks}.')
        return redirect('student_quiz_result', quiz_id=quiz.id)

    return render(request, 'student/take_quiz.html', {
        'quiz': quiz, 'questions': questions
    })


@login_required
def student_quiz_result(request, quiz_id):
    if request.user.role != 'student':
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id)
    attempt = get_object_or_404(QuizAttempt, student=request.user, quiz=quiz)
    return render(request, 'student/quiz_result.html', {
        'quiz': quiz, 'attempt': attempt
    })


@login_required
def student_ai_doubt(request):
    if request.user.role != 'student':
        return redirect('dashboard')

    answer = None
    question_text = None

    if request.method == 'POST':
        form = AIDoubtForm(request.POST)
        if form.is_valid():
            question_text = form.cleaned_data['question']
            answer = get_gemini_response(question_text)
            AIDoubtQuery.objects.create(
                student=request.user,
                question=question_text,
                answer=answer
            )
    else:
        form = AIDoubtForm()

    history = AIDoubtQuery.objects.filter(student=request.user)[:10]
    return render(request, 'student/ai_doubt.html', {
        'form': form, 'answer': answer, 'question': question_text, 'history': history
    })


def get_gemini_response(question):
    try:
        import google.generativeai as genai
        site_settings = SiteSettings.get_settings()
        api_key = site_settings.gemini_api_key
        if not api_key:
            return "Gemini API key not configured. Please ask admin to set it in Settings."
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(
            f"You are a helpful educational tutor for students in rural areas. "
            f"Explain concepts simply and clearly. Answer this doubt:\n\n{question}"
        )
        return response.text
    except Exception as e:
        return f"Sorry, the AI tutor is currently unavailable. Error: {str(e)}"


# ─── PARENT VIEWS ────────────────────────────────────────────

@login_required
def parent_link_child(request):
    if request.user.role != 'parent':
        return redirect('dashboard')
    if request.method == 'POST':
        form = ParentStudentForm(request.POST)
        if form.is_valid():
            link = form.save(commit=False)
            link.parent = request.user
            link.save()
            messages.success(request, 'Child linked successfully!')
            return redirect('dashboard')
    else:
        form = ParentStudentForm()
    return render(request, 'parent/link_child.html', {'form': form})


@login_required
def parent_child_performance(request, student_id):
    if request.user.role != 'parent':
        return redirect('dashboard')
    link = get_object_or_404(ParentStudent, parent=request.user, student_id=student_id)
    student = link.student
    courses = student.courses_enrolled.all()
    grades = Grade.objects.filter(student=student)
    practice_attempts = PracticeAttempt.objects.filter(student=student).order_by('-attempted_at')
    quiz_attempts = QuizAttempt.objects.filter(student=student).order_by('-attempted_at')

    course_stats = []
    for course in courses:
        course_grades = grades.filter(course=course)
        avg = course_grades.aggregate(avg=Avg('marks_obtained'))['avg'] or 0
        total_avg = course_grades.aggregate(avg=Avg('total_marks'))['avg'] or 1
        course_stats.append({
            'course': course,
            'grades': course_grades,
            'average_percentage': round((avg / total_avg) * 100, 2) if total_avg > 0 else 0,
        })

    return render(request, 'parent/child_performance.html', {
        'student': student,
        'course_stats': course_stats,
        'practice_attempts': practice_attempts,
        'quiz_attempts': quiz_attempts,
        'grades': grades,
    })


# ─── MESSAGING ───────────────────────────────────────────────

@login_required
def inbox(request):
    received = Message.objects.filter(receiver=request.user)
    sent = Message.objects.filter(sender=request.user)
    return render(request, 'messages/inbox.html', {'received': received, 'sent': sent})


@login_required
def send_message(request):
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.sender = request.user
            msg.save()
            Notification.objects.create(
                user=msg.receiver,
                title=f'New Message from {request.user.get_full_name()}',
                message=msg.subject,
                link='/messages/inbox/'
            )
            messages.success(request, 'Message sent!')
            return redirect('inbox')
    else:
        form = MessageForm()
        if request.user.role == 'parent':
            children_links = ParentStudent.objects.filter(parent=request.user)
            student_ids = [link.student_id for link in children_links]
            teacher_ids = Course.objects.filter(
                students__id__in=student_ids
            ).values_list('teacher_id', flat=True).distinct()
            form.fields['receiver'].queryset = User.objects.filter(id__in=teacher_ids)
        elif request.user.role == 'teacher':
            student_ids = User.objects.filter(
                courses_enrolled__teacher=request.user
            ).values_list('id', flat=True).distinct()
            parent_ids = ParentStudent.objects.filter(
                student_id__in=student_ids
            ).values_list('parent_id', flat=True).distinct()
            form.fields['receiver'].queryset = User.objects.filter(id__in=parent_ids)
        elif request.user.role == 'student':
            teacher_ids = request.user.courses_enrolled.values_list('teacher_id', flat=True).distinct()
            form.fields['receiver'].queryset = User.objects.filter(id__in=teacher_ids)

    return render(request, 'messages/send_message.html', {'form': form})


@login_required
def read_message(request, message_id):
    msg = get_object_or_404(Message, id=message_id, receiver=request.user)
    msg.is_read = True
    msg.save()
    return render(request, 'messages/read_message.html', {'msg': msg})
