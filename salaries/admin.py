from django.contrib import admin
from .models import Salary


@admin.register(Salary)
class SalaryAdmin(admin.ModelAdmin):

    list_display = (
        "teacher",
        "month",
        "year",
        "monthly_salary",
        "amount_paid",
        "balance",
        "status",
        "payment_date",
    )

    list_filter = (
        "month",
        "year",
        "status",
    )

    search_fields = (
        "teacher__name",
    )

    ordering = (
        "-year",
        "-month",
    )