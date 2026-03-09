from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Course, Material, Announcement, Grade,
    Discussion, ParentStudent, Message, PracticeQuestion,
    PracticeAttempt, AIDoubtQuery, Quiz, QuizQuestion,
    QuizAttempt, Notification, SiteSettings
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'class_level')
    list_filter = ('role', 'class_level')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone', 'profile_pic', 'class_level')}),
    )


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'class_level', 'teacher', 'created_at')
    list_filter = ('class_level',)
    filter_horizontal = ('students',)


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'material_type', 'uploaded_by', 'uploaded_at')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'announcement_type', 'created_by', 'created_at')
    list_filter = ('announcement_type',)


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'title', 'marks_obtained', 'total_marks', 'date')


@admin.register(Discussion)
class DiscussionAdmin(admin.ModelAdmin):
    list_display = ('course', 'author', 'created_at')


@admin.register(ParentStudent)
class ParentStudentAdmin(admin.ModelAdmin):
    list_display = ('parent', 'student')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'subject', 'is_read', 'created_at')


@admin.register(PracticeQuestion)
class PracticeQuestionAdmin(admin.ModelAdmin):
    list_display = ('question', 'course', 'correct_answer')


@admin.register(PracticeAttempt)
class PracticeAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'score', 'total', 'attempted_at')


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'is_active', 'time_limit_minutes', 'created_by', 'created_at')
    list_filter = ('is_active',)


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ('question', 'quiz', 'correct_answer', 'marks')


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'quiz', 'score', 'total_marks', 'attempted_at')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read',)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('gemini_api_key',)


@admin.register(AIDoubtQuery)
class AIDoubtQueryAdmin(admin.ModelAdmin):
    list_display = ('student', 'question', 'created_at')
