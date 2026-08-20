from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum

from accounts.mixins import PermissionRequiredMixin

from .models import Salary
from .forms import SalaryForm
from teachers.models import Teacher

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


# =========================================================
# SALARY LIST
# =========================================================

class SalaryListView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "salaries_view"

    model = Salary

    template_name = "salaries/salary_list.html"

    context_object_name = "salaries"

    paginate_by = 10

    def get_queryset(self):

        today = timezone.localdate()

        search = self.request.GET.get(
            "search",
            ""
        ).strip()

        salaries = Salary.objects.filter(
            month=today.month,
            year=today.year
        ).select_related(
            "teacher"
        )

        # =========================
        # SEARCH
        # =========================

        if search:

            salaries = salaries.filter(
                teacher__name__icontains=search
            )

        return salaries.order_by(
            "teacher__name"
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        today = timezone.localdate()

        salaries = context["paginator"].object_list

        # =========================
        # CURRENT MONTH
        # =========================

        context["current_month"] = today.strftime("%B")

        context["current_year"] = today.year

        # =========================
        # SEARCH
        # =========================

        context["search"] = self.request.GET.get(
            "search",
            ""
        )

        # =========================
        # RECORD COUNTS
        # =========================

        context["salary_count"] = salaries.count()

        context["paid_count"] = salaries.filter(
            status="Paid"
        ).count()

        context["partial_count"] = salaries.filter(
            status="Partial"
        ).count()

        context["unpaid_count"] = salaries.filter(
            status="Unpaid"
        ).count()

        context["pending_count"] = (
            context["partial_count"]
            + context["unpaid_count"]
        )

        # =========================
        # FINANCIAL SUMMARY
        # =========================

        summary = salaries.aggregate(
            total_salary=Sum("monthly_salary"),
            total_paid=Sum("amount_paid"),
            total_outstanding=Sum("balance"),
        )

        context["total_salary"] = (
            summary["total_salary"] or 0
        )

        context["total_paid"] = (
            summary["total_paid"] or 0
        )

        context["total_outstanding"] = (
            summary["total_outstanding"] or 0
        )

        return context


# =========================================================
# SALARY DETAIL
# =========================================================

class SalaryDetailView(
    PermissionRequiredMixin,
    DetailView
):

    permission_name = "salaries_view"

    model = Salary

    template_name = "salaries/salary_detail.html"

    context_object_name = "salary"


# =========================================================
# ADD SALARY
# =========================================================

class SalaryCreateView(
    PermissionRequiredMixin,
    CreateView
):

    permission_name = "salaries_add"

    model = Salary

    form_class = SalaryForm

    template_name = "salaries/salary_form.html"

    success_url = reverse_lazy(
        "salary_list"
    )

    def form_valid(self, form):

        messages.success(
            self.request,
            "Teacher salary successfully added."
        )

        return super().form_valid(form)


# =========================================================
# EDIT SALARY
# =========================================================

class SalaryUpdateView(
    PermissionRequiredMixin,
    UpdateView
):

    permission_name = "salaries_edit"

    model = Salary

    form_class = SalaryForm

    template_name = "salaries/salary_form.html"

    success_url = reverse_lazy(
        "salary_list"
    )

    def form_valid(self, form):

        messages.success(
            self.request,
            "Teacher salary successfully updated."
        )

        return super().form_valid(form)


# =========================================================
# DELETE SALARY
# =========================================================

class SalaryDeleteView(
    PermissionRequiredMixin,
    DeleteView
):

    permission_name = "salaries_delete"

    model = Salary

    template_name = "salaries/salary_confirm_delete.html"

    success_url = reverse_lazy(
        "salary_list"
    )

    def form_valid(self, form):

        messages.success(
            self.request,
            "Teacher salary successfully deleted."
        )

        return super().form_valid(form)


# =========================================================
# TEACHER SALARY HISTORY
# =========================================================

class TeacherSalaryHistoryView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "salaries_view"

    model = Salary

    template_name = "salaries/salary_history.html"

    context_object_name = "salaries"

    def get_queryset(self):

        teacher_id = self.kwargs["teacher_id"]

        return Salary.objects.filter(
            teacher_id=teacher_id
        ).order_by(
            "-year",
            "-month"
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        teacher_id = self.kwargs["teacher_id"]

        teacher = get_object_or_404(
            Teacher,
            id=teacher_id
        )

        salaries = context["salaries"]

        context["teacher"] = teacher

        # =========================
        # TOTAL SALARY
        # =========================

        context["total_salary"] = sum(
            salary.monthly_salary
            for salary in salaries
        )

        # =========================
        # TOTAL PAID
        # =========================

        context["total_paid"] = sum(
            salary.amount_paid
            for salary in salaries
        )

        # =========================
        # TOTAL BALANCE
        # =========================

        context["total_balance"] = sum(
            salary.balance
            for salary in salaries
        )

        return context


# =========================================================
# OUTSTANDING SALARIES
# =========================================================

class SalaryOutstandingView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "salaries_view"

    model = Salary

    template_name = "salaries/salary_outstanding.html"

    context_object_name = "salaries"

    def get_queryset(self):

        return (
            Salary.objects
            .filter(
                balance__gt=0
            )
            .select_related(
                "teacher"
            )
            .order_by(
                "-balance"
            )
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        salaries = context["salaries"]

        # =========================
        # FINANCIAL SUMMARY
        # =========================

        summary = salaries.aggregate(
            total_salary=Sum("monthly_salary"),
            total_paid=Sum("amount_paid"),
            total_outstanding=Sum("balance"),
        )

        context["total_salary"] = (
            summary["total_salary"] or 0
        )

        context["total_paid"] = (
            summary["total_paid"] or 0
        )

        context["total_outstanding"] = (
            summary["total_outstanding"] or 0
        )

        # =========================
        # OUTSTANDING RECORDS
        # =========================

        context["outstanding_count"] = (
            salaries.count()
        )

        return context


# =========================================================
# TEACHER SALARY REPORT
# =========================================================

@login_required
@permission_required("salaries_view")
def salary_report(request):

    today = timezone.localdate()

    month = request.GET.get(
        "month",
        today.month
    )

    year = request.GET.get(
        "year",
        today.year
    )

    search = request.GET.get(
        "search",
        ""
    ).strip()

    month = int(month)
    year = int(year)

    salaries = Salary.objects.filter(
        month=month,
        year=year
    ).select_related(
        "teacher"
    ).order_by(
        "teacher__name"
    )

    # =========================
    # SEARCH
    # =========================

    if search:

        salaries = salaries.filter(
            teacher__name__icontains=search
        )

    # =========================
    # SUMMARY
    # =========================

    summary = salaries.aggregate(
        total_salary=Sum("monthly_salary"),
        total_paid=Sum("amount_paid"),
        total_balance=Sum("balance"),
    )

    context = {

        "salaries": salaries,

        "total_salary":
            summary["total_salary"] or 0,

        "total_paid":
            summary["total_paid"] or 0,

        "total_balance":
            summary["total_balance"] or 0,

        "paid_count":
            salaries.filter(
                status="Paid"
            ).count(),

        "partial_count":
            salaries.filter(
                status="Partial"
            ).count(),

        "unpaid_count":
            salaries.filter(
                status="Unpaid"
            ).count(),

        "selected_month": month,

        "selected_year": year,

        "search": search,

        "months": [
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
        ],

        "years": range(
            today.year - 5,
            today.year + 1
        ),
    }

    return render(
        request,
        "salaries/salary_report.html",
        context
    )


# =========================================================
# TEACHER SALARY REPORT PDF
# =========================================================

@login_required
@permission_required("salaries_view")
def salary_report_pdf(request):

    today = timezone.localdate()

    month = int(
        request.GET.get(
            "month",
            today.month
        )
    )

    year = int(
        request.GET.get(
            "year",
            today.year
        )
    )

    salaries = Salary.objects.filter(
        month=month,
        year=year
    ).select_related(
        "teacher"
    ).order_by(
        "teacher__name"
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="teacher_salary_report.pdf"'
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
            "Teacher Salary Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            f"{month}/{year}",
            styles["Normal"]
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    data = [
        [
            "ID",
            "Teacher",
            "Salary",
            "Paid",
            "Balance",
            "Status",
        ]
    ]

    for salary in salaries:

        data.append(
            [
                salary.id,
                salary.teacher.name,
                str(salary.monthly_salary),
                str(salary.amount_paid),
                str(salary.balance),
                salary.status,
            ]
        )

    table = Table(
        data,
        repeatRows=1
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
                    7,
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
            ]
        )
    )

    elements.append(table)

    document.build(elements)

    return response


# =========================================================
# TEACHER SALARY REPORT EXCEL
# =========================================================

@login_required
@permission_required("salaries_view")
def salary_report_excel(request):

    today = timezone.localdate()

    month = int(
        request.GET.get(
            "month",
            today.month
        )
    )

    year = int(
        request.GET.get(
            "year",
            today.year
        )
    )

    salaries = Salary.objects.filter(
        month=month,
        year=year
    ).select_related(
        "teacher"
    ).order_by(
        "teacher__name"
    )

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Teacher Salaries"

    worksheet.append(
        [
            "ID",
            "Teacher",
            "Monthly Salary",
            "Amount Paid",
            "Balance",
            "Status",
            "Payment Date",
        ]
    )

    for salary in salaries:

        worksheet.append(
            [
                salary.id,
                salary.teacher.name,
                float(salary.monthly_salary),
                float(salary.amount_paid),
                float(salary.balance),
                salary.status,
                str(
                    salary.payment_date
                    or ""
                ),
            ]
        )

    # =========================
    # HEADER STYLE
    # =========================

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

    # =========================
    # COLUMN WIDTHS
    # =========================

    worksheet.column_dimensions["A"].width = 10
    worksheet.column_dimensions["B"].width = 25
    worksheet.column_dimensions["C"].width = 20
    worksheet.column_dimensions["D"].width = 20
    worksheet.column_dimensions["E"].width = 20
    worksheet.column_dimensions["F"].width = 15
    worksheet.column_dimensions["G"].width = 20

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="teacher_salary_report.xlsx"'
    )

    workbook.save(response)

    return response