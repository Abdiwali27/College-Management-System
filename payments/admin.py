from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "course",
        "month",
        "year",
        "monthly_fee",
        "amount_paid",
        "balance",
        "status",
        "payment_method",
    )

    list_filter = (
        "status",
        "month",
        "year",
        "payment_method",
        "course",
    )

    search_fields = (
        "student__name",
        "course__name",
    )

    ordering = (
        "-year",
        "-month",
    )