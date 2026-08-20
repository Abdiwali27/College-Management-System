from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.shortcuts import get_object_or_404
from django.contrib import messages

from django.db.models import Q

from accounts.mixins import PermissionRequiredMixin

from .forms import EnrollmentForm
from students.models import Student

from .models import Course, Enrollment
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import HttpResponse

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

from .models import Course


# =========================================================
# COURSE LIST
# SEARCH + PAGINATION
# =========================================================

class CourseListView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "courses_view"

    model = Course

    template_name = "courses/course_list.html"

    context_object_name = "courses"

    ordering = ["-id"]

    # 10 courses per page
    paginate_by = 10

    def get_queryset(self):

        queryset = Course.objects.all().order_by("-id")

        search_query = self.request.GET.get(
            "search",
            ""
        ).strip()

        if search_query:

            queryset = queryset.filter(
                Q(name__icontains=search_query)
                |
                Q(description__icontains=search_query)
            )

        return queryset

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context["search_query"] = self.request.GET.get(
            "search",
            ""
        )

        return context


# =========================================================
# COURSE DETAIL
# =========================================================

class CourseDetailView(
    PermissionRequiredMixin,
    DetailView
):

    permission_name = "courses_view"

    model = Course

    template_name = "courses/course_detail.html"

    context_object_name = "course"


# =========================================================
# ADD COURSE
# =========================================================

class CourseCreateView(
    PermissionRequiredMixin,
    CreateView
):

    permission_name = "courses_add"

    model = Course

    fields = [
        "name",
        "description",
        "duration",
        "fee",
    ]

    template_name = "courses/course_form.html"

    success_url = reverse_lazy("course_list")

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Course added successfully!"
        )

        return response


# =========================================================
# EDIT COURSE
# =========================================================

class CourseUpdateView(
    PermissionRequiredMixin,
    UpdateView
):

    permission_name = "courses_edit"

    model = Course

    fields = [
        "name",
        "description",
        "duration",
        "fee",
    ]

    template_name = "courses/course_form.html"

    success_url = reverse_lazy("course_list")

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Course updated successfully!"
        )

        return response


# =========================================================
# DELETE COURSE
# =========================================================

class CourseDeleteView(
    PermissionRequiredMixin,
    DeleteView
):

    permission_name = "courses_delete"

    model = Course

    template_name = "courses/course_confirm_delete.html"

    success_url = reverse_lazy("course_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Course deleted successfully!"
        )

        return super().form_valid(form)


# =========================================================
# ENROLL STUDENT
# =========================================================

class EnrollmentCreateView(
    PermissionRequiredMixin,
    CreateView
):

    permission_name = "courses_add"

    model = Enrollment

    form_class = EnrollmentForm

    template_name = "courses/enrollment_form.html"

    def form_valid(self, form):

        student_id = self.kwargs["student_id"]

        student = get_object_or_404(
            Student,
            pk=student_id
        )

        form.instance.student = student

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Student enrolled successfully!"
        )

        return response

    def get_success_url(self):

        return reverse_lazy(
            "student_detail",
            kwargs={
                "pk": self.object.student.pk
            }
        )


# =========================================================
# UPDATE ENROLLMENT STATUS
# =========================================================

class EnrollmentUpdateView(
    PermissionRequiredMixin,
    UpdateView
):

    permission_name = "courses_edit"

    model = Enrollment

    fields = [
        "status",
    ]

    template_name = "courses/enrollment_status_form.html"

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            "Enrollment status updated successfully!"
        )

        return response

    def get_success_url(self):

        return reverse_lazy(
            "student_detail",
            kwargs={
                "pk": self.object.student.pk
            }
        )
# =========================================================
# COURSE REPORT
# =========================================================

@login_required
@permission_required("courses_view")
def course_report(request):

    courses = Course.objects.all().order_by("name")

    return render(
        request,
        "courses/course_report.html",
        {
            "courses": courses,
        }
    )


# =========================================================
# COURSE REPORT PDF
# =========================================================

@login_required
@permission_required("courses_view")
def course_report_pdf(request):

    courses = Course.objects.all().order_by("name")

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="course_report.pdf"'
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

    elements.append(
        Paragraph(
            "College Management System",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            "Course Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    data = [
        [
            "ID",
            "Course Name",
        ]
    ]

    for course in courses:

        data.append(
            [
                course.id,
                course.name,
            ]
        )

    table = Table(
        data,
        colWidths=[
            70,
            400,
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
# COURSE REPORT EXCEL
# =========================================================

@login_required
@permission_required("courses_view")
def course_report_excel(request):

    courses = Course.objects.all().order_by("name")

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Courses"

    # Header

    worksheet.append(
        [
            "ID",
            "Course Name",
        ]
    )

    # Data

    for course in courses:

        worksheet.append(
            [
                course.id,
                course.name,
            ]
        )

    # Header styling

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

    # Column widths

    worksheet.column_dimensions["A"].width = 10
    worksheet.column_dimensions["B"].width = 35

    # Response

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="course_report.xlsx"'
    )

    workbook.save(response)

    return response