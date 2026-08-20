from django.db import models
from teachers.models import Teacher


class Salary(models.Model):

    MONTH_CHOICES = [
        (1, "January"),
        (2, "February"),
        (3, "March"),
        (4, "April"),
        (5, "May"),
        (6, "June"),
        (7, "July"),
        (8, "August"),
        (9, "September"),
        (10, "October"),
        (11, "November"),
        (12, "December"),
    ]

    STATUS_CHOICES = [
        ("Paid", "Paid"),
        ("Partial", "Partial"),
        ("Unpaid", "Unpaid"),
    ]

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="salaries"
    )

    month = models.IntegerField(
        choices=MONTH_CHOICES
    )

    year = models.PositiveIntegerField()

    monthly_salary = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Unpaid"
    )

    payment_date = models.DateField(
        null=True,
        blank=True
    )

    notes = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.teacher} - {self.get_month_display()} {self.year}"
    
    def save(self, *args, **kwargs):

         # Calculate balance
        self.balance = self.monthly_salary - self.amount_paid

        # Prevent negative balance
        if self.balance < 0:
            self.balance = 0

        # Automatically determine status
        if self.amount_paid >= self.monthly_salary:
            self.status = "Paid"

        elif self.amount_paid > 0:
            self.status = "Partial"

        else:
            self.status = "Unpaid"

        super().save(*args, **kwargs)

   