from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Sum, Count, Min, Max, Avg
from django.utils import timezone
import openpyxl

from accounts.mixins import PermissionRequiredMixin
 

from .models import Student
from .forms import StudentForm

from teachers.models import Teacher
from courses.models import Course
from payments.models import Payment
from salaries.models import Salary
from exam_app.models import ExamResult

from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from openpyxl import Workbook

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)
from openpyxl.styles import PatternFill, Font
from accounts.decorators import permission_required

 

# Haddii Enrollment model-kaagu ku jiro app-kan:
# from courses.models import Course, Enrollment


# =========================================================
# STUDENT LIST
# =========================================================

class StudentListView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "students_view"

    model = Student

    template_name = "students/student_list.html"

    context_object_name = "students"

    paginate_by = 10

    def get_queryset(self):

        query = self.request.GET.get("q")

        queryset = Student.objects.all()

        if query:

            queryset = queryset.filter(

                Q(name__icontains=query) |

                Q(email__icontains=query)

            )

        return queryset.order_by("name")

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context["total_students"] = self.get_queryset().count()

        return context


# =========================================================
# STUDENT DETAIL
# =========================================================

class StudentDetailView(
    PermissionRequiredMixin,
    DetailView
):

    permission_name = "students_view"

    model = Student

    template_name = "students/student_detail.html"

    context_object_name = "student"


# =========================================================
# ADD STUDENT
# =========================================================

class StudentCreateView(
    PermissionRequiredMixin,
    CreateView
):

    permission_name = "students_add"

    model = Student

    form_class = StudentForm

    template_name = "students/student_form.html"

    success_url = reverse_lazy("student_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Student added successfully."
        )

        return super().form_valid(form)

# =========================================================
# EDIT STUDENT
# =========================================================

class StudentUpdateView(
    PermissionRequiredMixin,
    UpdateView
):

    permission_name = "students_edit"

    model = Student

    form_class = StudentForm

    template_name = "students/student_form.html"

    success_url = reverse_lazy("student_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Student updated successfully."
        )

        return super().form_valid(form)

    def form_invalid(self, form):

        messages.error(
            self.request,
            "Please correct the errors."
        )

        return super().form_invalid(form)

# =========================================================
# DELETE STUDENT
# =========================================================

class StudentDeleteView(
    PermissionRequiredMixin,
    DeleteView
):

    permission_name = "students_delete"

    model = Student

    template_name = "students/student_confirm_delete.html"

    success_url = reverse_lazy("student_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Student deleted successfully."
        )

        return super().form_valid(form)

    def form_invalid(self, form):

        messages.error(
            self.request,
            "Please correct the errors."
        )

        return super().form_invalid(form)

# =========================================================
# TEST ERROR
# =========================================================

def test_error(request):

    x = 10 / 0

    return HttpResponse("Test Error")


# =========================================================
# STUDENT LIST FUNCTION
# =========================================================

@login_required
def student_list(request):

    students = Student.objects.all()

    return render(
        request,
        "students/student_list.html",
        {
            "students": students
        }
    )


# =========================================================
# DASHBOARD
# =========================================================
@login_required
def dashboard(request):

    today = timezone.localdate()

    current_year = today.year
    current_month = today.month

    profile = getattr(
        request.user,
        "profile",
        None
    )

    # =====================================================
    # PERMISSIONS
    # =====================================================

    is_admin = (
        profile
        and profile.role == "ADMIN"
    )

    students_view = (
        is_admin
        or (
            profile
            and profile.students_view
        )
    )

    teachers_view = (
        is_admin
        or (
            profile
            and profile.teachers_view
        )
    )

    courses_view = (
        is_admin
        or (
            profile
            and profile.courses_view
        )
    )

    payments_view = (
        is_admin
        or (
            profile
            and profile.payments_view
        )
    )

    salaries_view = (
        is_admin
        or (
            profile
            and profile.salaries_view
        )
    )

    exams_view = (
        is_admin
        or (
            profile
            and profile.exams_view
        )
    )

    # =====================================================
    # BASIC STATISTICS
    # =====================================================

    total_students = 0
    total_teachers = 0
    total_courses = 0
    total_exams = 0
    total_salary = 0

    if students_view:

        total_students = Student.objects.count()

    if teachers_view:

        total_teachers = Teacher.objects.count()

    if courses_view:

        total_courses = Course.objects.count()

    if exams_view:

        total_exams = ExamResult.objects.count()

    # =====================================================
    # TOTAL TEACHER SALARY
    # =====================================================

    if salaries_view:

        total_salary = (
            Teacher.objects.aggregate(
                total=Sum("salary")
            )["total"] or 0
        )

    # =====================================================
    # EXAM STATISTICS
    # =====================================================

    passed_exams = 0
    failed_exams = 0
    average_percentage = 0
    highest_percentage = 0
    lowest_percentage = 0

    if exams_view:

        exam_statistics = ExamResult.objects.aggregate(

            average_percentage=Avg(
                "percentage"
            ),

            highest_percentage=Max(
                "percentage"
            ),

            lowest_percentage=Min(
                "percentage"
            ),

        )

        average_percentage = (
            exam_statistics["average_percentage"] or 0
        )

        highest_percentage = (
            exam_statistics["highest_percentage"] or 0
        )

        lowest_percentage = (
            exam_statistics["lowest_percentage"] or 0
        )

        # -------------------------------------------------
        # PASSED
        # 60% iyo ka badan = Passed
        # -------------------------------------------------

        passed_exams = ExamResult.objects.filter(
            percentage__gte=60
        ).count()

        # -------------------------------------------------
        # FAILED
        # ka yar 60% = Failed
        # -------------------------------------------------

        failed_exams = ExamResult.objects.filter(
            percentage__lt=60
        ).count()

        average_percentage = round(
            float(average_percentage),
            2
        )

        highest_percentage = round(
            float(highest_percentage),
            2
        )

        lowest_percentage = round(
            float(lowest_percentage),
            2
        )

    # =====================================================
    # CURRENT MONTH STUDENT PAYMENTS
    # =====================================================

    student_total_paid = 0
    student_total_balance = 0

    if payments_view:

        current_student_payments = Payment.objects.filter(
            month=current_month,
            year=current_year
        )

        student_payment_summary = (
            current_student_payments.aggregate(
                total_paid=Sum("amount_paid"),
                total_balance=Sum("balance"),
            )
        )

        student_total_paid = (
            student_payment_summary["total_paid"] or 0
        )

        student_total_balance = (
            student_payment_summary["total_balance"] or 0
        )

    # =====================================================
    # CURRENT MONTH TEACHER SALARIES
    # =====================================================

    current_salary_paid = 0
    current_salary_balance = 0

    if salaries_view:

        current_teacher_salaries = Salary.objects.filter(
            month=current_month,
            year=current_year
        )

        salary_summary = (
            current_teacher_salaries.aggregate(
                total_paid=Sum("amount_paid"),
                total_balance=Sum("balance"),
            )
        )

        current_salary_paid = (
            salary_summary["total_paid"] or 0
        )

        current_salary_balance = (
            salary_summary["total_balance"] or 0
        )

    # =====================================================
    # TOTAL OUTSTANDING
    # =====================================================

    total_outstanding = 0

    if payments_view:

        total_outstanding += student_total_balance

    if salaries_view:

        total_outstanding += current_salary_balance

    # =====================================================
    # MONTHLY FINANCIAL CHART DATA
    # =====================================================

    months = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ]

    monthly_income = []
    monthly_expenses = []
    monthly_net = []

    for month_number in range(1, 13):

        # =================================================
        # MONEY IN
        # STUDENT PAYMENTS
        # =================================================

        income = 0

        if payments_view:

            income = (
                Payment.objects.filter(
                    month=month_number,
                    year=current_year
                ).aggregate(
                    total=Sum("amount_paid")
                )["total"] or 0
            )

        # =================================================
        # MONEY OUT
        # TEACHER SALARIES
        # =================================================

        expense = 0

        if salaries_view:

            expense = (
                Salary.objects.filter(
                    month=month_number,
                    year=current_year
                ).aggregate(
                    total=Sum("amount_paid")
                )["total"] or 0
            )

        income = float(income)
        expense = float(expense)

        monthly_income.append(income)

        monthly_expenses.append(expense)

        monthly_net.append(
            income - expense
        )

    # =====================================================
    # CONTEXT
    # =====================================================

    context = {

        # =================================================
        # PERMISSIONS
        # =================================================

        "students_view": students_view,
        "teachers_view": teachers_view,
        "courses_view": courses_view,
        "payments_view": payments_view,
        "salaries_view": salaries_view,
        "exams_view": exams_view,

        

        # =================================================
        # BASIC STATISTICS
        # =================================================

        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_courses": total_courses,
        "total_exams": total_exams,
        "total_salary": total_salary,

        # =================================================
        # EXAM STATISTICS
        # =================================================

        "passed_exams": passed_exams,
        "failed_exams": failed_exams,
        "average_percentage": average_percentage,
        "highest_percentage": highest_percentage,
        "lowest_percentage": lowest_percentage,

        # =================================================
        # CURRENT MONTH
        # =================================================

        "current_month": today.strftime("%B"),
        "current_year": current_year,

        # =================================================
        # STUDENT PAYMENTS
        # =================================================

        "student_total_paid": student_total_paid,
        "student_total_balance": student_total_balance,

        # =================================================
        # TEACHER SALARIES
        # =================================================

        "current_salary_paid": current_salary_paid,
        "current_salary_balance": current_salary_balance,

        # =================================================
        # OUTSTANDING
        # =================================================

        "total_outstanding": total_outstanding,

        # =================================================
        # FINANCIAL CHART
        # =================================================

        "chart_months": months,
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_net": monthly_net,
    }

    return render(
        request,
        "students/dashboard.html",
        context
    )
# =========================================================
# STUDENT REPORT
# =========================================================

@login_required
@permission_required("students_view")
def student_report(request):

    students = Student.objects.all().order_by("name")

    context = {
        "students": students,
    }

    return render(
        request,
        "students/student_report.html",
        context
    )


# =========================================================
# STUDENT REPORT PDF
# =========================================================

@login_required
@permission_required("students_view")
def student_report_pdf(request):

    students = Student.objects.all().order_by("name")

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="student_report.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30,
    )

    styles = getSampleStyleSheet()

    elements = []

    title = Paragraph(
        "College Management System",
        styles["Title"]
    )

    subtitle = Paragraph(
        "Student Report",
        styles["Heading2"]
    )

    elements.append(title)
    elements.append(subtitle)
    elements.append(Spacer(1, 20))

    data = [
        [
            "ID",
            "Name",
            "Email",
            "Age",
        ]
    ]

    for student in students:

        data.append(
            [
                student.id,
                student.name,
                student.email,
                student.age,
            ]
        )

    table = Table(
        data,
        colWidths=[
            50,
            150,
            220,
            50,
        ]
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#212529"),
                ),

                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),

                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey,
                ),

                (
                    "ALIGN",
                    (0, 0),
                    (-1, -1),
                    "CENTER",
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE",
                ),

                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#f8f9fa"),
                    ],
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    elements.append(table)

    document.build(elements)

    return response


# =========================================================
# STUDENT REPORT EXCEL
# =========================================================

@login_required
@permission_required("students_view")
def student_report_excel(request):

    students = Student.objects.all().order_by("name")

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Students"

    # Header
    worksheet.append(
        [
            "ID",
            "Name",
            "Email",
            "Age",
        ]
    )

    # Data
    for student in students:

        worksheet.append(
            [
                student.id,
                student.name,
                student.email,
                student.age,
            ]
        )

    # Header styling
    for cell in worksheet[1]:

        cell.font = cell.font.copy(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = openpyxl.styles.PatternFill(
            fill_type="solid",
            fgColor="212529"
        )

    # Column widths
    worksheet.column_dimensions["A"].width = 10
    worksheet.column_dimensions["B"].width = 25
    worksheet.column_dimensions["C"].width = 35
    worksheet.column_dimensions["D"].width = 10

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="student_report.xlsx"'
    )

    workbook.save(response)

    return response