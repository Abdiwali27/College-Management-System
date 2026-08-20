from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "role",
        "created_at",
    )

    list_filter = (
        "role",
    )

    search_fields = (
        "user__username",
        "user__first_name",
        "user__last_name",
    )

    fieldsets = (

        # =====================================================
        # USER INFORMATION
        # =====================================================

        (
            "User Information",
            {
                "fields": (
                    "user",
                    "role",
                )
            }
        ),

        # =====================================================
        # STUDENTS
        # =====================================================

        (
            "Students Permissions",
            {
                "fields": (
                    "students_view",
                    "students_add",
                    "students_edit",
                    "students_delete",
                )
            }
        ),

        # =====================================================
        # TEACHERS
        # =====================================================

        (
            "Teachers Permissions",
            {
                "fields": (
                    "teachers_view",
                    "teachers_add",
                    "teachers_edit",
                    "teachers_delete",
                )
            }
        ),

        # =====================================================
        # COURSES
        # =====================================================

        (
            "Courses Permissions",
            {
                "fields": (
                    "courses_view",
                    "courses_add",
                    "courses_edit",
                    "courses_delete",
                )
            }
        ),

        # =====================================================
        # EXAMS
        # =====================================================

        (
            "Exams Permissions",
            {
                "fields": (
                    "exams_view",
                    "exams_add",
                    "exams_edit",
                    "exams_delete",
                )
            }
        ),

        # =====================================================
        # PAYMENTS
        # =====================================================

        (
            "Payments Permissions",
            {
                "fields": (
                    "payments_view",
                    "payments_add",
                    "payments_edit",
                    "payments_delete",
                )
            }
        ),

        # =====================================================
        # SALARIES
        # =====================================================

        (
            "Salaries Permissions",
            {
                "fields": (
                    "salaries_view",
                    "salaries_add",
                    "salaries_edit",
                    "salaries_delete",
                )
            }
        ),

        # =====================================================
        # USER MANAGEMENT
        # =====================================================

        (
            "User Management Permissions",
            {
                "fields": (
                    "users_view",
                    "users_add",
                    "users_edit",
                    "users_delete",
                )
            }
        ),

        # =====================================================
        # REPORTS
        # =====================================================

        (
            "Reports Permissions",
            {
                "fields": (
                    "reports_view",
                )
            }
        ),

        # =====================================================
        # DATE
        # =====================================================

        (
            "Dates",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            }
        ),
    )