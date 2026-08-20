from django.db import models
from students.models import Student
from courses.models import Course


class Payment(models.Model):

    STATUS_CHOICES = [
        ("Paid", "Paid"),
        ("Partial", "Partial"),
        ("Unpaid", "Unpaid"),
    ]

    PAYMENT_METHOD_CHOICES = [
        ("Cash", "Cash"),
        ("Bank", "Bank"),
        ("Other", "Other"),
    ]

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

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    month = models.PositiveSmallIntegerField(
        choices=MONTH_CHOICES
    )

    year = models.PositiveIntegerField()

    monthly_fee = models.DecimalField(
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

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default="Cash"
    )

    note = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def save(self, *args, **kwargs):

        # Calculate balance
        self.balance = self.monthly_fee - self.amount_paid

        # Calculate status
        if self.amount_paid == 0:
            self.status = "Unpaid"

        elif self.amount_paid < self.monthly_fee:
            self.status = "Partial"

        else:
            self.status = "Paid"

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.student} - {self.month}/{self.year}"
def save(self, *args, **kwargs):

    self.balance = self.monthly_fee - self.amount_paid

    if self.amount_paid >= self.monthly_fee:
        self.amount_paid = self.monthly_fee
        self.balance = 0
        self.status = "Paid"

    elif self.amount_paid > 0:
        self.status = "Partial"

    else:
        self.status = "Unpaid"

    super().save(*args, **kwargs)