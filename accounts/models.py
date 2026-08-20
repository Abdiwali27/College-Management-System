from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    # =====================================================
    # ROLES
    # =====================================================

    ROLE_CHOICES = [
        ("ADMIN", "Admin"),
        ("REGISTER", "Register"),
        ("CASHIER", "Cashier"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="REGISTER",
    )

    # =====================================================
    # STUDENTS PERMISSIONS
    # =====================================================

    students_view = models.BooleanField(default=False)
    students_add = models.BooleanField(default=False)
    students_edit = models.BooleanField(default=False)
    students_delete = models.BooleanField(default=False)

    # =====================================================
    # TEACHERS PERMISSIONS
    # =====================================================

    teachers_view = models.BooleanField(default=False)
    teachers_add = models.BooleanField(default=False)
    teachers_edit = models.BooleanField(default=False)
    teachers_delete = models.BooleanField(default=False)

    # =====================================================
    # COURSES PERMISSIONS
    # =====================================================

    courses_view = models.BooleanField(default=False)
    courses_add = models.BooleanField(default=False)
    courses_edit = models.BooleanField(default=False)
    courses_delete = models.BooleanField(default=False)

    # =====================================================
    # EXAMS PERMISSIONS
    # =====================================================

    exams_view = models.BooleanField(default=False)
    exams_add = models.BooleanField(default=False)
    exams_edit = models.BooleanField(default=False)
    exams_delete = models.BooleanField(default=False)

    # =====================================================
    # PAYMENTS PERMISSIONS
    # =====================================================

    payments_view = models.BooleanField(default=False)
    payments_add = models.BooleanField(default=False)
    payments_edit = models.BooleanField(default=False)
    payments_delete = models.BooleanField(default=False)

    # =====================================================
    # SALARIES PERMISSIONS
    # =====================================================

    salaries_view = models.BooleanField(default=False)
    salaries_add = models.BooleanField(default=False)
    salaries_edit = models.BooleanField(default=False)
    salaries_delete = models.BooleanField(default=False)

    # =====================================================
    # USER MANAGEMENT PERMISSIONS
    # =====================================================

    users_view = models.BooleanField(default=False)
    users_add = models.BooleanField(default=False)
    users_edit = models.BooleanField(default=False)
    users_delete = models.BooleanField(default=False)

    # =====================================================
# REPORTS PERMISSIONS
# =====================================================

    reports_view = models.BooleanField(default=False)

    # =====================================================
    # DATE
    # =====================================================

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    # =====================================================
    # META
    # =====================================================

    class Meta:
        ordering = ["user__username"]

    # =====================================================
    # STRING
    # =====================================================

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"