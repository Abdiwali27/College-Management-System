from django import forms
from .models import Payment


class PaymentForm(forms.ModelForm):

    class Meta:
        model = Payment

        fields = [
            "student",
            "course",
            "month",
            "year",
            "monthly_fee",
            "amount_paid",
            "payment_date",
            "payment_method",
            "note",
        ]

        widgets = {

            "student": forms.Select(
                attrs={
                    "class": "form-select"
                }
            ),

            "course": forms.Select(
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
                    "placeholder": "2026"
                }
            ),

            "monthly_fee": forms.NumberInput(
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

            "payment_method": forms.Select(
                attrs={
                    "class": "form-select"
                }
            ),

            "note": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Payment note..."
                }
            ),
        }

    def clean(self):

        cleaned_data = super().clean()

        monthly_fee = cleaned_data.get("monthly_fee")
        amount_paid = cleaned_data.get("amount_paid")

        if monthly_fee is not None and monthly_fee < 0:

            self.add_error(
                "monthly_fee",
                "Monthly fee cannot be negative."
            )

        if amount_paid is not None and amount_paid < 0:

            self.add_error(
                "amount_paid",
                "Amount paid cannot be negative."
            )

        if (
            monthly_fee is not None
            and amount_paid is not None
            and amount_paid > monthly_fee
        ):

            self.add_error(
                "amount_paid",
                "Amount paid cannot be greater than monthly fee."
            )

        return cleaned_data