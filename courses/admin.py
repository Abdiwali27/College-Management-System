from django.contrib import admin
from .models import Course, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "duration",
        "fee",
        "created_at",
    )

    search_fields = (
        "name",
        "description",
    )


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "course",
        "enrollment_date",
        "status",
    )

    list_filter = (
        "status",
        "course",
    )

    search_fields = (
        "student__name",
        "course__name",
    )