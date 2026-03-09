from django.core.management.base import BaseCommand
from core.models import (
    User, Course, Announcement, Grade, Discussion,
    ParentStudent, Message, PracticeQuestion,
    Quiz, QuizQuestion, Notification, SiteSettings
)


PASSWORD = 'eduhub123'


class Command(BaseCommand):
    help = 'Load comprehensive mock data for EduHub'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating mock data...')

        # ── ADMIN ────────────────────────────
        admin = User.objects.create_superuser(
            username='admin', email='admin@eduhub.com', password=PASSWORD,
            first_name='Admin', last_name='User', role='teacher'
        )

        # ── TEACHERS ─────────────────────────
        teachers = {}
        teacher_data = [
            ('t_ramesh', 'Ramesh', 'Kumar', 'ramesh@eduhub.com', '9876543210'),
            ('t_priya', 'Priya', 'Sharma', 'priya@eduhub.com', '9876543211'),
            ('t_suresh', 'Suresh', 'Reddy', 'suresh@eduhub.com', '9876543212'),
            ('t_lakshmi', 'Lakshmi', 'Devi', 'lakshmi@eduhub.com', '9876543213'),
            ('t_rajesh', 'Rajesh', 'Patel', 'rajesh@eduhub.com', '9876543214'),
        ]
        for uname, fn, ln, email, phone in teacher_data:
            t = User.objects.create_user(
                username=uname, password=PASSWORD, email=email,
                first_name=fn, last_name=ln, role='teacher', phone=phone
            )
            teachers[uname] = t
        self.stdout.write(f'  Created {len(teachers)} teachers')

        # ── STUDENTS ─────────────────────────
        students = {}
        student_data = [
            # Class 1
            ('s_aarav', 'Aarav', 'Singh', 1), ('s_diya', 'Diya', 'Patel', 1),
            ('s_vivaan', 'Vivaan', 'Sharma', 1),
            # Class 2
            ('s_ananya', 'Ananya', 'Reddy', 2), ('s_arjun', 'Arjun', 'Kumar', 2),
            ('s_isha', 'Isha', 'Gupta', 2),
            # Class 3
            ('s_rohan', 'Rohan', 'Mishra', 3), ('s_sneha', 'Sneha', 'Joshi', 3),
            ('s_kavya', 'Kavya', 'Nair', 3),
            # Class 4
            ('s_aditya', 'Aditya', 'Verma', 4), ('s_meera', 'Meera', 'Das', 4),
            ('s_dev', 'Dev', 'Rao', 4),
            # Class 5
            ('s_priya_s', 'Priya', 'Sen', 5), ('s_rahul', 'Rahul', 'Yadav', 5),
            ('s_neha', 'Neha', 'Chauhan', 5),
            # Class 6
            ('s_kiran', 'Kiran', 'Patil', 6), ('s_amit', 'Amit', 'Thakur', 6),
            ('s_pooja', 'Pooja', 'Sahu', 6),
            # Class 7
            ('s_sanjay', 'Sanjay', 'Rathore', 7), ('s_deepa', 'Deepa', 'Meena', 7),
            ('s_ravi', 'Ravi', 'Tiwari', 7),
            # Class 8
            ('s_sunil', 'Sunil', 'Bhatt', 8), ('s_rekha', 'Rekha', 'Agarwal', 8),
            ('s_vijay', 'Vijay', 'Pandey', 8),
            # Class 9
            ('s_manish', 'Manish', 'Dubey', 9), ('s_swati', 'Swati', 'Saxena', 9),
            ('s_ajay', 'Ajay', 'Chowdhury', 9),
            # Class 10
            ('s_mohan', 'Mohan', 'Mehta', 10), ('s_geeta', 'Geeta', 'Iyer', 10),
            ('s_ramya', 'Ramya', 'Hegde', 10),
        ]
        for uname, fn, ln, cl in student_data:
            s = User.objects.create_user(
                username=uname, password=PASSWORD,
                email=f'{uname}@eduhub.com',
                first_name=fn, last_name=ln, role='student',
                class_level=cl, phone=f'98765{str(cl).zfill(2)}001'
            )
            students[uname] = s
        self.stdout.write(f'  Created {len(students)} students (Class 1-10)')

        # ── PARENTS ──────────────────────────
        parents = {}
        parent_data = [
            ('p_rajiv', 'Rajiv', 'Singh', 's_aarav'),
            ('p_sunita', 'Sunita', 'Patel', 's_diya'),
            ('p_mohan_p', 'Mohan', 'Reddy', 's_ananya'),
            ('p_kamla', 'Kamla', 'Kumar', 's_arjun'),
            ('p_suresh_p', 'Suresh', 'Mishra', 's_rohan'),
            ('p_anita', 'Anita', 'Verma', 's_aditya'),
            ('p_dinesh', 'Dinesh', 'Sen', 's_priya_s'),
            ('p_geeta_p', 'Geeta', 'Patil', 's_kiran'),
            ('p_ramesh_p', 'Ramesh', 'Rathore', 's_sanjay'),
            ('p_sarla', 'Sarla', 'Mehta', 's_mohan'),
        ]
        for uname, fn, ln, child_uname in parent_data:
            p = User.objects.create_user(
                username=uname, password=PASSWORD,
                email=f'{uname}@eduhub.com',
                first_name=fn, last_name=ln, role='parent'
            )
            ParentStudent.objects.create(parent=p, student=students[child_uname])
            parents[uname] = p
        self.stdout.write(f'  Created {len(parents)} parents with linked children')

        # ── COURSES ──────────────────────────
        courses = {}
        course_data = [
            # Class 1-2 (t_ramesh)
            ('Mathematics - Class 1', 'Basic counting, numbers 1-100, addition and subtraction fundamentals.', 1, 't_ramesh'),
            ('English - Class 1', 'Alphabets, basic words, simple sentences and reading practice.', 1, 't_ramesh'),
            ('Hindi - Class 1', 'Hindi alphabets (Varnamala), basic Hindi words and sentences.', 1, 't_ramesh'),
            ('Mathematics - Class 2', 'Addition, subtraction with carry, basic multiplication tables (2-5).', 2, 't_ramesh'),
            ('English - Class 2', 'Simple stories, grammar basics, sentence formation.', 2, 't_ramesh'),
            # Class 3-4 (t_priya)
            ('Mathematics - Class 3', 'Multiplication, division, fractions introduction, shapes and patterns.', 3, 't_priya'),
            ('Science - Class 3', 'Plants, animals, food, shelter - our environment.', 3, 't_priya'),
            ('Mathematics - Class 4', 'Large numbers, factors, multiples, geometry basics.', 4, 't_priya'),
            ('Science - Class 4', 'Matter, force, simple machines, human body basics.', 4, 't_priya'),
            ('English - Class 4', 'Comprehension, essay writing, grammar - tenses and parts of speech.', 4, 't_priya'),
            # Class 5-6 (t_suresh)
            ('Mathematics - Class 5', 'Decimals, percentages, area and perimeter, data handling.', 5, 't_suresh'),
            ('Science - Class 5', 'Living and non-living things, water cycle, solar system.', 5, 't_suresh'),
            ('Social Studies - Class 5', 'India - states and capitals, freedom struggle, civic duties.', 5, 't_suresh'),
            ('Mathematics - Class 6', 'Integers, algebra introduction, ratio and proportion.', 6, 't_suresh'),
            ('Science - Class 6', 'Components of food, fibre to fabric, body movements.', 6, 't_suresh'),
            # Class 7-8 (t_lakshmi)
            ('Mathematics - Class 7', 'Rational numbers, algebraic expressions, triangles, data handling.', 7, 't_lakshmi'),
            ('Science - Class 7', 'Nutrition, acids-bases, heat, light, forests.', 7, 't_lakshmi'),
            ('Social Science - Class 7', 'Medieval India, democracy, environment and natural resources.', 7, 't_lakshmi'),
            ('Mathematics - Class 8', 'Linear equations, quadrilaterals, cubes and cube roots.', 8, 't_lakshmi'),
            ('Science - Class 8', 'Crop production, microorganisms, metals and non-metals.', 8, 't_lakshmi'),
            # Class 9-10 (t_rajesh)
            ('Mathematics - Class 9', 'Number systems, polynomials, coordinate geometry, Euclid geometry.', 9, 't_rajesh'),
            ('Science - Class 9', 'Motion, force, atoms, tissues, natural resources.', 9, 't_rajesh'),
            ('Social Science - Class 9', 'French Revolution, India physical features, democracy, economics.', 9, 't_rajesh'),
            ('Mathematics - Class 10', 'Real numbers, quadratic equations, trigonometry, statistics.', 10, 't_rajesh'),
            ('Science - Class 10', 'Chemical reactions, life processes, electricity, magnetic effects.', 10, 't_rajesh'),
            ('Social Science - Class 10', 'Nationalism, federalism, development, globalisation.', 10, 't_rajesh'),
        ]
        for name, desc, cl, teacher_uname in course_data:
            c = Course.objects.create(
                name=name, description=desc, class_level=cl,
                teacher=teachers[teacher_uname]
            )
            # Auto-enroll students of same class
            class_students = User.objects.filter(role='student', class_level=cl)
            c.students.set(class_students)
            courses[name] = c
        self.stdout.write(f'  Created {len(courses)} courses across Classes 1-10')

        # ── ANNOUNCEMENTS ────────────────────
        announcements_data = [
            ('Welcome to Mathematics!', 'Welcome students! This semester we will cover exciting topics. Be regular and practice daily.', 'general'),
            ('Homework Submission Reminder', 'Please submit your homework by Friday. Late submissions will not be accepted.', 'general'),
            ('New Study Material Available', 'I have uploaded new study materials for Chapter 3. Please download and study.', 'material'),
            ('Unit Test Next Week', 'Unit test will be conducted next week. Revise chapters 1-3.', 'general'),
            ('Grades Published', 'Mid-term exam grades have been published. Check your grades section.', 'grade'),
        ]
        for c_name, course_obj in list(courses.items())[:15]:
            for title, content, a_type in announcements_data[:3]:
                Announcement.objects.create(
                    title=f'{title}', content=content,
                    announcement_type=a_type, course=course_obj,
                    created_by=course_obj.teacher
                )
        self.stdout.write('  Created announcements for courses')

        # ── GRADES ───────────────────────────
        grade_data = [
            ('Mid-Term Exam', 78, 100, 'Good performance'),
            ('Unit Test 1', 18, 25, 'Well done'),
            ('Assignment 1', 9, 10, 'Excellent'),
            ('Quiz Score', 15, 20, 'Good effort'),
            ('Unit Test 2', 20, 25, 'Keep it up'),
        ]
        for c_name, course_obj in courses.items():
            for student in course_obj.students.all():
                import random
                for title, marks, total, remark in grade_data:
                    variation = random.randint(-15, 10)
                    actual_marks = max(0, min(total, marks + variation))
                    Grade.objects.create(
                        student=student, course=course_obj,
                        title=title, marks_obtained=actual_marks,
                        total_marks=total, remarks=remark
                    )
        self.stdout.write('  Created grades for all students in all courses')

        # ── PRACTICE QUESTIONS ───────────────
        practice_data = {
            1: [
                ('What is 5 + 3?', '6', '7', '8', '9', 'C'),
                ('Which is the biggest number? 12, 8, 15, 10', '12', '8', '15', '10', 'C'),
                ('How many days in a week?', '5', '6', '7', '8', 'C'),
            ],
            2: [
                ('What is 12 + 15?', '25', '27', '30', '22', 'B'),
                ('What is 5 x 3?', '10', '15', '20', '12', 'B'),
                ('Which number comes after 99?', '98', '100', '101', '90', 'B'),
            ],
            3: [
                ('What is 24 / 6?', '3', '4', '5', '6', 'B'),
                ('What is the shape with 4 equal sides?', 'Rectangle', 'Triangle', 'Square', 'Circle', 'C'),
                ('What is half of 50?', '20', '30', '25', '15', 'C'),
            ],
            4: [
                ('What is the LCM of 4 and 6?', '10', '12', '24', '8', 'B'),
                ('How many sides does a hexagon have?', '4', '5', '6', '7', 'C'),
                ('What is 125 x 8?', '1000', '800', '900', '1100', 'A'),
            ],
            5: [
                ('What is 25% of 200?', '25', '40', '50', '75', 'C'),
                ('How many planets in our solar system?', '7', '8', '9', '10', 'B'),
                ('What is the perimeter of a square with side 5cm?', '15cm', '20cm', '25cm', '10cm', 'B'),
            ],
            6: [
                ('What is -5 + 8?', '3', '-3', '13', '-13', 'A'),
                ('Simplify: 2x + 3x', '5x', '6x', '5x2', '6', 'A'),
                ('What is the ratio of 15:25 in simplest form?', '3:5', '1:2', '5:3', '15:25', 'A'),
            ],
            7: [
                ('What is the value of (-3) x (-4)?', '-12', '12', '-7', '7', 'B'),
                ('The sum of angles in a triangle is?', '90', '180', '270', '360', 'B'),
                ('Which acid is present in lemon?', 'Acetic acid', 'Citric acid', 'Lactic acid', 'Tartaric acid', 'B'),
            ],
            8: [
                ('Solve: 2x + 5 = 15', 'x=3', 'x=5', 'x=10', 'x=7', 'B'),
                ('What is the cube root of 27?', '3', '9', '27', '6', 'A'),
                ('Which metal is liquid at room temperature?', 'Iron', 'Gold', 'Mercury', 'Silver', 'C'),
            ],
            9: [
                ('Is sqrt(2) rational or irrational?', 'Rational', 'Irrational', 'Integer', 'Whole number', 'B'),
                ('What is the SI unit of force?', 'Joule', 'Watt', 'Newton', 'Pascal', 'C'),
                ('Who started the French Revolution?', 'Napoleon', 'The people', 'King Louis XVI', 'Third Estate', 'D'),
            ],
            10: [
                ('The quadratic formula is x = ?', '(-b+sqrt(D))/2a', '(-b+-sqrt(D))/2a', 'b/2a', 'b+-sqrt(D)', 'B'),
                ('What is the chemical formula of water?', 'H2O2', 'HO', 'H2O', 'OH2', 'C'),
                ('sin(30) = ?', '1/2', '1', '0', 'sqrt(3)/2', 'A'),
                ('Ohms law states V = ?', 'IR', 'I/R', 'R/I', 'I+R', 'A'),
            ],
        }
        for c_name, course_obj in courses.items():
            cl = course_obj.class_level
            if cl in practice_data:
                for q_data in practice_data[cl]:
                    PracticeQuestion.objects.create(
                        course=course_obj, question=q_data[0],
                        option_a=q_data[1], option_b=q_data[2],
                        option_c=q_data[3], option_d=q_data[4],
                        correct_answer=q_data[5], created_by=course_obj.teacher
                    )
        self.stdout.write('  Created practice questions for all class levels')

        # ── QUIZZES ──────────────────────────
        quiz_questions_data = {
            5: [
                ('What is 0.5 as a fraction?', '1/2', '1/3', '1/4', '1/5', 'A', 2),
                ('The capital of India is?', 'Mumbai', 'Delhi', 'Kolkata', 'Chennai', 'B', 1),
                ('Water boils at what temperature?', '50C', '80C', '100C', '120C', 'C', 2),
                ('Which planet is known as Red Planet?', 'Jupiter', 'Venus', 'Mars', 'Saturn', 'C', 1),
                ('What is the national animal of India?', 'Lion', 'Tiger', 'Elephant', 'Peacock', 'B', 1),
            ],
            8: [
                ('Solve: 3x - 7 = 14', 'x=5', 'x=7', 'x=3', 'x=21', 'B', 2),
                ('What is the square root of 144?', '10', '11', '12', '14', 'C', 2),
                ('Nitrogen fixation is done by?', 'Fungi', 'Rhizobium', 'Algae', 'Virus', 'B', 2),
                ('Which is the largest organ in human body?', 'Heart', 'Liver', 'Skin', 'Brain', 'C', 1),
                ('What is the formula of methane?', 'CH4', 'C2H6', 'CH3', 'CO2', 'A', 2),
            ],
            10: [
                ('If alpha and beta are roots of x2-5x+6=0, alpha+beta=?', '5', '6', '-5', '-6', 'A', 2),
                ('What is the pH of pure water?', '0', '7', '14', '1', 'B', 2),
                ('Resistance is measured in?', 'Ampere', 'Volt', 'Ohm', 'Watt', 'C', 2),
                ('The treaty of Versailles was signed in?', '1918', '1919', '1920', '1921', 'B', 1),
                ('tan(45) = ?', '0', '1', 'sqrt(2)', '1/sqrt(2)', 'B', 2),
                ('Photosynthesis occurs in?', 'Mitochondria', 'Chloroplast', 'Nucleus', 'Ribosome', 'B', 2),
            ],
        }

        for cl, q_list in quiz_questions_data.items():
            matching_courses = Course.objects.filter(class_level=cl)
            if matching_courses.exists():
                course = matching_courses.first()
                quiz = Quiz.objects.create(
                    title=f'Class {cl} Mid-Term Quiz',
                    description=f'Comprehensive quiz covering all subjects for Class {cl} students.',
                    course=course, created_by=course.teacher,
                    is_active=True, time_limit_minutes=20
                )
                for q_data in q_list:
                    QuizQuestion.objects.create(
                        quiz=quiz, question=q_data[0],
                        option_a=q_data[1], option_b=q_data[2],
                        option_c=q_data[3], option_d=q_data[4],
                        correct_answer=q_data[5], marks=q_data[6]
                    )
                # Create announcement for quiz
                Announcement.objects.create(
                    title=f'Quiz Available: {quiz.title}',
                    content=f'A new quiz "{quiz.title}" is now available! It has {len(q_list)} questions. Go attempt it now!',
                    announcement_type='quiz', course=course,
                    created_by=course.teacher
                )
                # Notify students
                for student in course.students.all():
                    Notification.objects.create(
                        user=student,
                        title=f'New Quiz: {quiz.title}',
                        message=f'Quiz available in {course.name}. {len(q_list)} questions, 20 min.',
                        link=f'/student/quiz/{quiz.id}/'
                    )
        self.stdout.write('  Created quizzes for Class 5, 8, and 10 with notifications')

        # ── DISCUSSIONS ──────────────────────
        discussion_msgs = [
            ('Can you explain the concept of fractions again?',),
            ('I found Chapter 2 very interesting!',),
            ('When is the next test?',),
            ('Thank you for the extra study material.',),
        ]
        for c_name, course_obj in list(courses.items())[:10]:
            student_list = list(course_obj.students.all())
            if student_list:
                for i, (msg,) in enumerate(discussion_msgs):
                    Discussion.objects.create(
                        course=course_obj, author=student_list[i % len(student_list)],
                        message=msg
                    )
                Discussion.objects.create(
                    course=course_obj, author=course_obj.teacher,
                    message='Great questions everyone! Keep asking doubts. I am here to help.'
                )
        self.stdout.write('  Created discussion messages')

        # ── MESSAGES ─────────────────────────
        msg_data = [
            ('p_rajiv', 't_ramesh', 'About Aarav', 'Dear teacher, how is Aarav performing? Please share feedback.'),
            ('t_ramesh', 'p_rajiv', 'Re: About Aarav', 'Dear parent, Aarav is doing well in Mathematics. Keep encouraging him.'),
            ('p_sunita', 't_ramesh', 'Diya attendance', 'My daughter Diya was unwell last week. Please share the missed work.'),
            ('t_ramesh', 'p_sunita', 'Re: Diya attendance', 'No worries. I have shared extra materials. She can catch up.'),
            ('p_mohan_p', 't_ramesh', 'Ananya progress', 'How is Ananya doing in English class?'),
            ('p_sarla', 't_rajesh', 'Mohan board exam', 'Can you guide Mohan for board exam preparation?'),
            ('t_rajesh', 'p_sarla', 'Re: Mohan board exam', 'Sure! I will provide extra practice papers and guidance.'),
        ]
        all_users = {**teachers, **parents}
        for sender_u, receiver_u, subj, body in msg_data:
            s = all_users.get(sender_u) or admin
            r = all_users.get(receiver_u) or admin
            Message.objects.create(sender=s, receiver=r, subject=subj, body=body)
        self.stdout.write('  Created messages between parents and teachers')

        # ── NOTIFICATIONS ────────────────────
        for uname, student_obj in list(students.items())[:15]:
            Notification.objects.create(
                user=student_obj,
                title='Welcome to EduHub!',
                message='You have been auto-enrolled in your class courses. Explore your dashboard!',
                link='/dashboard/'
            )
        self.stdout.write('  Created welcome notifications')

        # ── SITE SETTINGS ────────────────────
        SiteSettings.objects.get_or_create(pk=1, defaults={'gemini_api_key': ''})
        self.stdout.write('  Created site settings')

        self.stdout.write(self.style.SUCCESS('\nMock data loaded successfully!'))
        self.stdout.write(self.style.SUCCESS(f'All passwords: {PASSWORD}'))
        self.stdout.write(self.style.SUCCESS('Admin: admin / eduhub123'))
