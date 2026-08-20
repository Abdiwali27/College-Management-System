from django import forms

from students.models import Student
from courses.models import Course

from .models import Exam, ExamResult


class ExamResultForm(forms.ModelForm):

    # =====================================================
    # STUDENT
    # =====================================================

    student = forms.ModelChoiceField(
        queryset=Student.objects.all().order_by("name"),
        empty_label="-- Select Student --",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    # =====================================================
    # EXAM NAME
    # =====================================================

    exam_name = forms.CharField(
        label="Exam Name",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Example: Midterm Exam",
            }
        ),
    )

    # =====================================================
    # COURSE
    # =====================================================

    course = forms.ModelChoiceField(
        queryset=Course.objects.all().order_by("name"),
        empty_label="-- Select Course --",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    # =====================================================
    # EXAM DATE
    # =====================================================

    exam_date = forms.DateField(
        label="Exam Date",
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    # =====================================================
    # TOTAL MARKS
    # =====================================================

    total_marks = forms.IntegerField(
        label="Total Marks",
        min_value=1,
        initial=100,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "placeholder": "Example: 100",
            }
        ),
    )

    # =====================================================
    # MARKS OBTAINED
    # =====================================================

    marks_obtained = forms.DecimalField(
        label="Marks Obtained",
        min_value=0,
        decimal_places=2,
        max_digits=6,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter marks obtained",
                "step": "0.01",
            }
        ),
    )

    # =====================================================
    # META
    # =====================================================

    class Meta:

        model = ExamResult

        fields = [
            "student",
            "exam_name",
            "course",
            "exam_date",
            "total_marks",
            "marks_obtained",
        ]

    # =====================================================
    # INITIAL DATA
    # =====================================================

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # Students
        self.fields["student"].queryset = (
            Student.objects.all().order_by("name")
        )

        # Courses
        self.fields["course"].queryset = (
            Course.objects.all().order_by("name")
        )

        # =================================================
        # UPDATE EXISTING RESULT
        # =================================================

        if self.instance and self.instance.pk:

            # IMPORTANT:
            # Only access exam if exam_id exists.

            if self.instance.exam_id:

                exam = self.instance.exam

                self.fields["exam_name"].initial = exam.name

                self.fields["course"].initial = exam.course

                self.fields["exam_date"].initial = exam.exam_date

                self.fields["total_marks"].initial = exam.total_marks

    # =====================================================
    # VALIDATION
    # =====================================================

    def clean(self):

        cleaned_data = super().clean()

        total_marks = cleaned_data.get("total_marks")

        marks_obtained = cleaned_data.get("marks_obtained")

        student = cleaned_data.get("student")

        # =================================================
        # MARKS VALIDATION
        # =================================================

        if (
            total_marks is not None
            and marks_obtained is not None
        ):

            if marks_obtained > total_marks:

                raise forms.ValidationError(
                    "Marks obtained cannot be greater than total marks."
                )

        # =================================================
        # DUPLICATE RESULT CHECK
        # =================================================

        # IMPORTANT:
        # For NEW result, there is no exam yet.
        #
        # Therefore we ONLY check duplicate when
        # updating an existing result.

        if (
            student
            and self.instance
            and self.instance.pk
            and self.instance.exam_id
        ):

            exam = self.instance.exam

            existing_result = ExamResult.objects.filter(
                exam=exam,
                student=student,
            ).exclude(
                pk=self.instance.pk
            ).exists()

            if existing_result:

                raise forms.ValidationError(
                    "This student already has a result for this exam."
                )

        return cleaned_data

    # =====================================================
    # SAVE
    # =====================================================

    def save(self, commit=True):

        result = super().save(commit=False)

        # =================================================
        # FORM DATA
        # =================================================

        exam_name = self.cleaned_data["exam_name"]

        course = self.cleaned_data["course"]

        exam_date = self.cleaned_data["exam_date"]

        total_marks = self.cleaned_data["total_marks"]

        # =================================================
        # EXISTING RESULT
        # =================================================

        if result.pk and result.exam_id:

            exam = result.exam

            exam.name = exam_name

            exam.course = course

            exam.exam_date = exam_date

            exam.total_marks = total_marks

            exam.save()

        # =================================================
        # NEW RESULT
        # =================================================

        else:

            exam = Exam.objects.create(

                name=exam_name,

                course=course,

                exam_date=exam_date,

                total_marks=total_marks,

            )

        # =================================================
        # CONNECT RESULT TO EXAM
        # =================================================

        result.exam = exam

        # =================================================
        # SAVE RESULT
        # =================================================

        if commit:

            result.save()

        return result