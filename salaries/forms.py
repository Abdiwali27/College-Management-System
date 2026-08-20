from django import forms
from django.utils import timezone

from .models import Salary


class SalaryForm(forms.ModelForm):

    class Meta:
        model = Salary

        fields = [
            "teacher",
            "month",
            "year",
            "monthly_salary",
            "amount_paid",
            "payment_date",
            "notes",
        ]

        widgets = {

            "teacher": forms.Select(
                attrs={
                    "class": "form-select"
                }
            ),

            "month": forms.Select(
                attrs={
                    "class": "form-select"
                }
            ),

            "year": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": "2020"
                }
            ),

            "monthly_salary": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01",
                    "min": "0"
                }
            ),

            "amount_paid": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01",
                    "min": "0"
                }
            ),

            "payment_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date"
                }
            ),

            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Optional notes..."
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # New Salary
        if not self.instance.pk:

            today = timezone.localdate()

            self.fields["month"].initial = today.month
            self.fields["year"].initial = today.year
            self.fields["payment_date"].initial = today

        # Labels
        self.fields["monthly_salary"].label = "Monthly Salary"
        self.fields["amount_paid"].label = "Amount Paid"
        self.fields["payment_date"].label = "Payment Date"
        
    def clean_amount_paid(self):

        amount_paid = self.cleaned_data.get("amount_paid")
        monthly_salary = self.cleaned_data.get("monthly_salary")

        if amount_paid is not None and monthly_salary is not None:

            if amount_paid > monthly_salary:

                raise forms.ValidationError(
                "Amount paid cannot be greater than the monthly salary."
            )

        return amount_paid

