from django import forms
from .models import Course
from .models import Enrollment


class CourseForm(forms.ModelForm):

    class Meta:
        model = Course
        fields = ["name", "description", "duration", "fee"]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter course name",
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Enter course description",
                "rows": 6,
            }),

            "duration": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. 4 Years",
            }),

            "fee": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter course fee",
            }),
        }

       



class EnrollmentForm(forms.ModelForm):

    class Meta:
        model = Enrollment

        fields = [
            "course",
            "status",
        ]

        widgets = {
            "course": forms.Select(
                attrs={
                    "class": "form-select"
                }
            ),

            "status": forms.Select(
                choices=[
                    ("Active", "Active"),
                    ("Completed", "Completed"),
                    ("Dropped", "Dropped"),
                ],
                attrs={
                    "class": "form-select"
                }
            ),
        }