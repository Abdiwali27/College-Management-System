from django.contrib import messages
from django.urls import reverse_lazy

from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from django.db.models import Avg, Max, Min, Count

from django.shortcuts import render, get_object_or_404

from accounts.mixins import PermissionRequiredMixin

from .forms import ExamResultForm
from .models import ExamResult, Exam

from courses.models import Course
from students.models import Student

from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)

from accounts.decorators import permission_required

from .models import ExamResult


# =====================================================
# EXAM RESULT LIST
# =====================================================

class ExamListView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "exams_view"

    model = ExamResult

    template_name = "exams/exam_list.html"

    context_object_name = "results"

    def get_queryset(self):

        queryset = ExamResult.objects.select_related(
            "student",
            "exam",
            "exam__course",
        )

        # =============================================
        # SEARCH STUDENT
        # =============================================

        search = self.request.GET.get("search")

        if search:

            queryset = queryset.filter(
                student__name__icontains=search
            )

        # =============================================
        # FILTER EXAM
        # =============================================

        exam = self.request.GET.get("exam")

        if exam:

            queryset = queryset.filter(
                exam_id=exam
            )

        # =============================================
        # FILTER COURSE
        # =============================================

        course = self.request.GET.get("course")

        if course:

            queryset = queryset.filter(
                exam__course_id=course
            )

        # =============================================
        # FILTER GRADE
        # =============================================

        grade = self.request.GET.get("grade")

        if grade:

            queryset = queryset.filter(
                grade=grade
            )

        return queryset.order_by(
            "-exam__exam_date",
            "student__name",
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context["exams"] = Exam.objects.all()

        context["courses"] = Course.objects.all()

        return context


# =====================================================
# EXAM RESULT DETAIL
# =====================================================

class ExamDetailView(
    PermissionRequiredMixin,
    DetailView
):

    permission_name = "exams_view"

    model = ExamResult

    template_name = "exams/exam_detail.html"

    context_object_name = "result"


# =====================================================
# CREATE EXAM RESULT
# =====================================================

class ExamCreateView(
    PermissionRequiredMixin,
    CreateView
):

    permission_name = "exams_add"

    model = ExamResult

    form_class = ExamResultForm

    template_name = "exams/exam_form.html"

    success_url = reverse_lazy("exam_list")

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Exam result added successfully."
        )

        return response


# =====================================================
# UPDATE EXAM RESULT
# =====================================================

class ExamUpdateView(
    PermissionRequiredMixin,
    UpdateView
):

    permission_name = "exams_edit"

    model = ExamResult

    form_class = ExamResultForm

    template_name = "exams/exam_form.html"

    success_url = reverse_lazy("exam_list")

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Exam result updated successfully."
        )

        return response


# =====================================================
# DELETE EXAM RESULT
# =====================================================

class ExamDeleteView(
    PermissionRequiredMixin,
    DeleteView
):

    permission_name = "exams_delete"

    model = ExamResult

    template_name = "exams/exam_confirm_delete.html"

    success_url = reverse_lazy("exam_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Exam result deleted successfully."
        )

        return super().form_valid(form)


# =====================================================
# STUDENT PERFORMANCE
# =====================================================

class StudentPerformanceView(
    PermissionRequiredMixin,
    DetailView
):

    permission_name = "exams_view"

    model = Student

    template_name = "exams/student_performance.html"

    context_object_name = "student"

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        student = self.object

        # =============================================
        # STUDENT RESULTS
        # =============================================

        results = ExamResult.objects.filter(
            student=student
        ).select_related(
            "exam",
            "exam__course"
        ).order_by(
            "-exam__exam_date"
        )

        # =============================================
        # EXAM STATISTICS
        # =============================================

        statistics = results.aggregate(

            total_exams=Count("id"),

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

        total_exams = (
            statistics["total_exams"] or 0
        )

        average_percentage = (
            statistics["average_percentage"] or 0
        )

        highest_percentage = (
            statistics["highest_percentage"] or 0
        )

        lowest_percentage = (
            statistics["lowest_percentage"] or 0
        )

        # =============================================
        # PASSED / FAILED
        # =============================================

        passed_exams = results.filter(
            percentage__gte=60
        ).count()

        failed_exams = results.filter(
            percentage__lt=60
        ).count()

        # =============================================
        # CONTEXT
        # =============================================

        context.update({

            "results": results,

            "total_exams":
                total_exams,

            "average_percentage":
                average_percentage,

            "highest_percentage":
                highest_percentage,

            "lowest_percentage":
                lowest_percentage,

            "passed_exams":
                passed_exams,

            "failed_exams":
                failed_exams,

        })

        return context
# =========================================================
# EXAM & RESULTS REPORT
# =========================================================

@login_required
@permission_required("exams_view")
def exam_report(request):

    results = (
        ExamResult.objects
        .select_related(
            "exam",
            "exam__course",
            "student",
        )
        .order_by(
            "exam__name",
            "student__name",
        )
    )

    return render(
        request,
        "exams/exam_report.html",
        {
            "results": results,
        }
    )


# =========================================================
# EXAM & RESULTS REPORT PDF
# =========================================================

@login_required
@permission_required("exams_view")
def exam_report_pdf(request):

    results = (
        ExamResult.objects
        .select_related(
            "exam",
            "exam__course",
            "student",
        )
        .order_by(
            "exam__name",
            "student__name",
        )
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="exam_results_report.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=25,
        bottomMargin=25,
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "College Management System",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            "Exam & Results Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Spacer(1, 15)
    )

    data = [
        [
            "ID",
            "Student",
            "Exam",
            "Course",
            "Date",
            "Total",
            "Marks",
            "Percentage",
            "Grade",
            "Status",
        ]
    ]

    for result in results:

        status = (
            "Passed"
            if result.percentage >= 60
            else "Failed"
        )

        data.append(
            [
                result.id,
                result.student.name,
                result.exam.name,
                result.exam.course,
                result.exam.exam_date.strftime(
                    "%Y-%m-%d"
                ),
                result.exam.total_marks,
                result.marks_obtained,
                f"{result.percentage}%",
                result.grade,
                status,
            ]
        )

    table = Table(
        data,
        repeatRows=1,
        colWidths=[
            30,
            90,
            90,
            90,
            65,
            45,
            50,
            65,
            45,
            55,
        ],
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
                    6,
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    elements.append(table)

    document.build(elements)

    return response


# =========================================================
# EXAM & RESULTS REPORT EXCEL
# =========================================================

@login_required
@permission_required("exams_view")
def exam_report_excel(request):

    results = (
        ExamResult.objects
        .select_related(
            "exam",
            "exam__course",
            "student",
        )
        .order_by(
            "exam__name",
            "student__name",
        )
    )

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Exam Results"

    # =====================================================
    # HEADER
    # =====================================================

    worksheet.append(
        [
            "ID",
            "Student",
            "Exam",
            "Course",
            "Exam Date",
            "Total Marks",
            "Marks Obtained",
            "Percentage",
            "Grade",
            "Status",
        ]
    )

    # =====================================================
    # DATA
    # =====================================================

    for result in results:

        status = (
            "Passed"
            if result.percentage >= 60
            else "Failed"
        )

        worksheet.append(
            [
                result.id,
                result.student.name,
                result.exam.name,
                str(result.exam.course),
                result.exam.exam_date,
                result.exam.total_marks,
                float(result.marks_obtained),
                float(result.percentage),
                result.grade,
                status,
            ]
        )

    # =====================================================
    # HEADER STYLE
    # =====================================================

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="212529"
    )

    header_font = Font(
        bold=True,
        color="FFFFFF"
    )

    for cell in worksheet[1]:

        cell.fill = header_fill
        cell.font = header_font

    # =====================================================
    # COLUMN WIDTHS
    # =====================================================

    worksheet.column_dimensions["A"].width = 10
    worksheet.column_dimensions["B"].width = 25
    worksheet.column_dimensions["C"].width = 25
    worksheet.column_dimensions["D"].width = 25
    worksheet.column_dimensions["E"].width = 15
    worksheet.column_dimensions["F"].width = 15
    worksheet.column_dimensions["G"].width = 18
    worksheet.column_dimensions["H"].width = 15
    worksheet.column_dimensions["I"].width = 10
    worksheet.column_dimensions["J"].width = 12

    # =====================================================
    # RESPONSE
    # =====================================================

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="exam_results_report.xlsx"'
    )

    workbook.save(response)

    return response
 