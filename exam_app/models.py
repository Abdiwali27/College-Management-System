from django.db import models
from students.models import Student
from courses.models import Course


class Exam(models.Model):

    name = models.CharField(
        max_length=100
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="exams"
    )

    exam_date = models.DateField()

    total_marks = models.PositiveIntegerField(
        default=100
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-exam_date"]

    def __str__(self):
        return f"{self.name} - {self.course}"


class ExamResult(models.Model):

    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="results"
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="exam_results"
    )

    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2
    )

    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        editable=False
    )

    grade = models.CharField(
        max_length=2,
        editable=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["exam", "student"],
                name="unique_student_exam_result"
            )
        ]

    def save(self, *args, **kwargs):

        # ==============================
        # CALCULATE PERCENTAGE
        # ==============================

        if self.exam.total_marks > 0:

            self.percentage = (
                self.marks_obtained /
                self.exam.total_marks
            ) * 100

        else:

            self.percentage = 0


        # ==============================
        # CALCULATE GRADE
        # ==============================

        if self.percentage >= 90:

            self.grade = "A"

        elif self.percentage >= 80:

            self.grade = "B"

        elif self.percentage >= 70:

            self.grade = "C"

        elif self.percentage >= 60:

            self.grade = "D"

        else:

            self.grade = "F"


        super().save(*args, **kwargs)


    def __str__(self):

        return (
            f"{self.student} - "
            f"{self.exam} - "
            f"{self.grade}"
        )