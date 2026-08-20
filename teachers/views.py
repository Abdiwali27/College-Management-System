from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

from accounts.decorators import permission_required
from accounts.mixins import PermissionRequiredMixin

from .models import Teacher
from .forms import TeacherForm
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font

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

from accounts.decorators import permission_required

# =========================================================
# TEACHER LIST
# SEARCH + PAGINATION
# =========================================================

@login_required
@permission_required("teachers_view")
def teacher_list(request):

    # -----------------------------------------------------
    # SEARCH
    # -----------------------------------------------------

    search_query = request.GET.get("search", "").strip()

    teachers = Teacher.objects.all().order_by("-id")

    if search_query:

        teachers = teachers.filter(
            name__icontains=search_query
        ) | teachers.filter(
            subject__icontains=search_query
        )

    # -----------------------------------------------------
    # PAGINATION
    # 10 TEACHERS PER PAGE
    # -----------------------------------------------------

    paginator = Paginator(
        teachers,
        10
    )

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(
        page_number
    )

    context = {
        "teachers": page_obj,
        "page_obj": page_obj,
        "search_query": search_query,
    }

    return render(
        request,
        "teachers/teacher_list.html",
        context
    )


# =========================================================
# TEACHER DETAIL
# =========================================================

@login_required
@permission_required("teachers_view")
def teacher_detail(request, pk):

    teacher = get_object_or_404(
        Teacher,
        pk=pk
    )

    context = {
        "teacher": teacher,
    }

    return render(
        request,
        "teachers/teacher_detail.html",
        context
    )


# =========================================================
# TEACHER CREATE
# =========================================================

class TeacherCreateView(
    PermissionRequiredMixin,
    CreateView
):

    permission_name = "teachers_add"

    model = Teacher

    form_class = TeacherForm

    template_name = "teachers/teacher_form.html"

    success_url = reverse_lazy(
        "teacher_list"
    )

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Teacher added successfully!"
        )

        return response


# =========================================================
# TEACHER UPDATE
# =========================================================

class TeacherUpdateView(
    PermissionRequiredMixin,
    UpdateView
):

    permission_name = "teachers_edit"

    model = Teacher

    form_class = TeacherForm

    template_name = "teachers/teacher_form.html"

    success_url = reverse_lazy(
        "teacher_list"
    )

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Teacher updated successfully!"
        )

        return response


# =========================================================
# TEACHER DELETE
# =========================================================

class TeacherDeleteView(
    PermissionRequiredMixin,
    DeleteView
):

    permission_name = "teachers_delete"

    model = Teacher

    template_name = "teachers/teacher_confirm_delete.html"

    success_url = reverse_lazy(
        "teacher_list"
    )

    def form_valid(self, form):

        messages.success(
            self.request,
            "Teacher deleted successfully!"
        )

        return super().form_valid(form)

# =========================================================
# TEACHER REPORT
# =========================================================

@login_required
@permission_required("teachers_view")
def teacher_report(request):

    teachers = Teacher.objects.all().order_by("name")

    context = {
        "teachers": teachers,
    }

    return render(
        request,
        "teachers/teacher_report.html",
        context
    )


# =========================================================
# TEACHER REPORT PDF
# =========================================================

@login_required
@permission_required("teachers_view")
def teacher_report_pdf(request):

    teachers = Teacher.objects.all().order_by("name")

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="teacher_report.pdf"'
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
        "Teacher Report",
        styles["Heading2"]
    )

    elements.append(title)
    elements.append(subtitle)
    elements.append(Spacer(1, 20))

    data = [
        [
            "ID",
            "Name",
            "Subject",
            "Salary",
        ]
    ]

    for teacher in teachers:

        data.append(
            [
                teacher.id,
                teacher.name,
                teacher.subject,
                f"${teacher.salary}",
            ]
        )

    table = Table(
        data,
        colWidths=[
            50,
            170,
            170,
            100,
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
# TEACHER REPORT EXCEL
# =========================================================

@login_required
@permission_required("teachers_view")
def teacher_report_excel(request):

    teachers = Teacher.objects.all().order_by("name")

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Teachers"

    # =====================================================
    # HEADER
    # =====================================================

    worksheet.append(
        [
            "ID",
            "Name",
            "Subject",
            "Salary",
        ]
    )

    # =====================================================
    # DATA
    # =====================================================

    for teacher in teachers:

        worksheet.append(
            [
                teacher.id,
                teacher.name,
                teacher.subject,
                float(teacher.salary),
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
    worksheet.column_dimensions["B"].width = 30
    worksheet.column_dimensions["C"].width = 30
    worksheet.column_dimensions["D"].width = 20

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
        'attachment; filename="teacher_report.xlsx"'
    )

    workbook.save(response)

    return response