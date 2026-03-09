from django.db import models
from django.contrib.auth.models import AbstractUser


CLASS_CHOICES = [(i, f'Class {i}') for i in range(1, 11)]


class User(AbstractUser):
    ROLE_CHOICES = (
        ('teacher', 'Teacher'),
        ('student', 'Student'),
        ('parent', 'Parent'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, blank=True)
    profile_pic = models.ImageField(upload_to='profiles/', blank=True, null=True)
    class_level = models.IntegerField(choices=CLASS_CHOICES, null=True, blank=True)

    def __str__(self):
        name = self.get_full_name() or self.username
        if self.role == 'student' and self.class_level:
            return f"{name} (Class {self.class_level})"
        return f"{name} ({self.role})"


class Course(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    class_level = models.IntegerField(choices=CLASS_CHOICES, default=1)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='courses_teaching', limit_choices_to={'role': 'teacher'})
    students = models.ManyToManyField(User, related_name='courses_enrolled', blank=True, limit_choices_to={'role': 'student'})
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (Class {self.class_level})"


class Material(models.Model):
    MATERIAL_TYPES = (
        ('video', 'Video'),
        ('document', 'Document'),
        ('link', 'Link'),
        ('other', 'Other'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    material_type = models.CharField(max_length=10, choices=MATERIAL_TYPES, default='document')
    file = models.FileField(upload_to='materials/')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='materials')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Announcement(models.Model):
    ANNOUNCEMENT_TYPES = (
        ('general', 'General'),
        ('quiz', 'Quiz Available'),
        ('material', 'New Material'),
        ('grade', 'Grades Published'),
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    announcement_type = models.CharField(max_length=10, choices=ANNOUNCEMENT_TYPES, default='general')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='announcements')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Grade(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='grades', limit_choices_to={'role': 'student'})
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='grades')
    title = models.CharField(max_length=200)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    total_marks = models.DecimalField(max_digits=5, decimal_places=2)
    remarks = models.TextField(blank=True)
    date = models.DateField(auto_now_add=True)

    def percentage(self):
        if self.total_marks > 0:
            return round((self.marks_obtained / self.total_marks) * 100, 2)
        return 0

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.title}: {self.marks_obtained}/{self.total_marks}"


class Discussion(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='discussions')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.get_full_name()}: {self.message[:50]}"


class ParentStudent(models.Model):
    parent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='children', limit_choices_to={'role': 'parent'})
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='parents_link', limit_choices_to={'role': 'student'})

    class Meta:
        unique_together = ('parent', 'student')

    def __str__(self):
        return f"{self.parent.get_full_name()} -> {self.student.get_full_name()}"


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    subject = models.CharField(max_length=200)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sender} -> {self.receiver}: {self.subject}"


class PracticeQuestion(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='practice_questions')
    question = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.question[:80]


class PracticeAttempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='practice_attempts')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    score = models.IntegerField()
    total = models.IntegerField()
    attempted_at = models.DateTimeField(auto_now_add=True)

    def percentage(self):
        if self.total > 0:
            return round((self.score / self.total) * 100, 2)
        return 0

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.course.name}: {self.score}/{self.total}"


class Quiz(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='quizzes')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=False)
    time_limit_minutes = models.IntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Quizzes'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.course.name})"

    def question_count(self):
        return self.quiz_questions.count()


class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='quiz_questions')
    question = models.TextField()
    option_a = models.CharField(max_length=300)
    option_b = models.CharField(max_length=300)
    option_c = models.CharField(max_length=300)
    option_d = models.CharField(max_length=300)
    correct_answer = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')])
    marks = models.IntegerField(default=1)

    def __str__(self):
        return self.question[:80]


class QuizAttempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.IntegerField()
    total_marks = models.IntegerField()
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'quiz')

    def percentage(self):
        if self.total_marks > 0:
            return round((self.score / self.total_marks) * 100, 2)
        return 0

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.quiz.title}: {self.score}/{self.total_marks}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.title}"


class SiteSettings(models.Model):
    gemini_api_key = models.CharField(max_length=200, blank=True, default='')

    class Meta:
        verbose_name_plural = 'Site Settings'

    def __str__(self):
        return 'Site Settings'

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class AIDoubtQuery(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doubt_queries')
    question = models.TextField()
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.get_full_name()}: {self.question[:50]}"
