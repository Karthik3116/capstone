from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Notifications
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/<int:notif_id>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),

    # Settings
    path('settings/', views.site_settings_view, name='site_settings'),

    # Teacher
    path('teacher/create-course/', views.teacher_create_course, name='teacher_create_course'),
    path('teacher/course/<int:course_id>/', views.teacher_course_detail, name='teacher_course_detail'),
    path('teacher/course/<int:course_id>/add-student/', views.teacher_add_student, name='teacher_add_student'),
    path('teacher/course/<int:course_id>/upload-material/', views.teacher_upload_material, name='teacher_upload_material'),
    path('teacher/course/<int:course_id>/add-announcement/', views.teacher_add_announcement, name='teacher_add_announcement'),
    path('teacher/course/<int:course_id>/add-grade/', views.teacher_add_grade, name='teacher_add_grade'),
    path('teacher/course/<int:course_id>/add-practice/', views.teacher_add_practice, name='teacher_add_practice'),
    path('teacher/course/<int:course_id>/create-quiz/', views.teacher_create_quiz, name='teacher_create_quiz'),
    path('teacher/quiz/<int:quiz_id>/', views.teacher_quiz_detail, name='teacher_quiz_detail'),
    path('teacher/quiz/<int:quiz_id>/add-question/', views.teacher_add_quiz_question, name='teacher_add_quiz_question'),
    path('teacher/quiz/<int:quiz_id>/toggle/', views.teacher_toggle_quiz, name='teacher_toggle_quiz'),

    # Student
    path('student/course/<int:course_id>/', views.student_course_detail, name='student_course_detail'),
    path('student/course/<int:course_id>/discussion/', views.student_discussion, name='student_discussion'),
    path('student/course/<int:course_id>/practice/', views.student_practice, name='student_practice'),
    path('student/quiz/<int:quiz_id>/', views.student_take_quiz, name='student_take_quiz'),
    path('student/quiz/<int:quiz_id>/result/', views.student_quiz_result, name='student_quiz_result'),
    path('student/ai-doubt/', views.student_ai_doubt, name='student_ai_doubt'),

    # Parent
    path('parent/link-child/', views.parent_link_child, name='parent_link_child'),
    path('parent/child/<int:student_id>/performance/', views.parent_child_performance, name='parent_child_performance'),

    # Messages
    path('messages/inbox/', views.inbox, name='inbox'),
    path('messages/send/', views.send_message, name='send_message'),
    path('messages/<int:message_id>/', views.read_message, name='read_message'),
]
