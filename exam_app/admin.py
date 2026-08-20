from django.contrib import admin

from .models import Exam, ExamResult


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "course",
        "exam_date",
        "total_marks",
    )

    list_filter = (
        "course",
        "exam_date",
    )

    search_fields = (
        "name",
    )


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "exam",
        "marks_obtained",
        "percentage",
        "grade",
    )

    list_filter = (
        "grade",
        "exam",
    )

    search_fields = (
        "student__name",
        "exam__name",
    )