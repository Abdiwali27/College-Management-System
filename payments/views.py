import calendar

from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
    TemplateView,
)
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Sum

from accounts.mixins import PermissionRequiredMixin

from .models import Payment
from .forms import PaymentForm
from students.models import Student

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render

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

from .models import Payment


# =========================================================
# PAYMENT LIST
# =========================================================

# =========================================================
# PAYMENT LIST
# =========================================================

class PaymentListView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "payments_view"

    model = Payment

    template_name = "payments/payment_list.html"

    context_object_name = "payments"

    paginate_by = 10

    def get_queryset(self):

        today = timezone.localdate()

        queryset = Payment.objects.filter(
            month=today.month,
            year=today.year
        ).select_related(
            "student",
            "course"
        ).order_by(
            "student__name"
        )

        # -------------------------------------------------
        # SEARCH
        # -------------------------------------------------

        search_query = self.request.GET.get(
            "search",
            ""
        ).strip()

        if search_query:

            from django.db.models import Q

            queryset = queryset.filter(

                Q(student__name__icontains=search_query)

                |

                Q(course__name__icontains=search_query)

                |

                Q(status__icontains=search_query)

            )

        return queryset

    # =====================================================
    # CONTEXT
    # =====================================================

    def get_context_data(self, **kwargs):

        context = super().get_context_data(
            **kwargs
        )

        today = timezone.localdate()

        context["current_month"] = today.strftime(
            "%B"
        )

        context["current_year"] = today.year

        # -------------------------------------------------
        # SEARCH QUERY
        # -------------------------------------------------

        context["search_query"] = self.request.GET.get(
            "search",
            ""
        ).strip()

        return context

# =========================================================
# PAYMENT DETAIL
# =========================================================

class PaymentDetailView(
    PermissionRequiredMixin,
    DetailView
):

    permission_name = "payments_view"

    model = Payment

    template_name = "payments/payment_detail.html"

    context_object_name = "payment"


# =========================================================
# PAYMENT CREATE
# =========================================================

class PaymentCreateView(
    PermissionRequiredMixin,
    CreateView
):

    permission_name = "payments_add"

    model = Payment

    form_class = PaymentForm

    template_name = "payments/payment_form.html"

    success_url = reverse_lazy("payment_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Payment successfully added."
        )

        return super().form_valid(form)


# =========================================================
# PAYMENT UPDATE
# =========================================================

class PaymentUpdateView(
    PermissionRequiredMixin,
    UpdateView
):

    permission_name = "payments_edit"

    model = Payment

    form_class = PaymentForm

    template_name = "payments/payment_form.html"

    success_url = reverse_lazy("payment_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Payment successfully updated."
        )

        return super().form_valid(form)


# =========================================================
# PAYMENT DELETE
# =========================================================

class PaymentDeleteView(
    PermissionRequiredMixin,
    DeleteView
):

    permission_name = "payments_delete"

    model = Payment

    template_name = "payments/payment_confirm_delete.html"

    success_url = reverse_lazy("payment_list")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Payment successfully deleted."
        )

        return super().form_valid(form)


# =========================================================
# STUDENT PAYMENT HISTORY
# =========================================================

class StudentPaymentHistoryView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "payments_view"

    model = Payment

    template_name = "payments/payment_history.html"

    context_object_name = "payments"

    def get_queryset(self):

        student_id = self.kwargs["student_id"]

        return Payment.objects.filter(
            student_id=student_id
        ).order_by(
            "-year",
            "-month"
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        student_id = self.kwargs["student_id"]

        student = get_object_or_404(
            Student,
            id=student_id
        )

        payments = context["payments"]

        context["student"] = student

        context["total_fee"] = sum(
            payment.monthly_fee
            for payment in payments
        )

        context["total_paid"] = sum(
            payment.amount_paid
            for payment in payments
        )

        context["total_balance"] = sum(
            payment.balance
            for payment in payments
        )

        return context


# =========================================================
# OUTSTANDING FEES
# =========================================================

class OutstandingFeesView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "payments_view"

    model = Payment

    template_name = "payments/outstanding_fees.html"

    context_object_name = "payments"

    def get_queryset(self):

        today = timezone.localdate()

        return Payment.objects.filter(
            year=today.year,
            month=today.month,
            balance__gt=0
        ).select_related(
            "student",
            "course"
        ).order_by(
            "-balance"
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        payments = context["payments"]

        context["total_outstanding"] = (
            payments.aggregate(
                total=Sum("balance")
            )["total"] or 0
        )

        context["outstanding_count"] = payments.count()

        today = timezone.localdate()

        context["current_month"] = today.strftime("%B")
        context["current_year"] = today.year

        return context


# =========================================================
# PAYMENT BALANCE SUMMARY
# =========================================================

class PaymentBalanceSummaryView(
    PermissionRequiredMixin,
    ListView
):

    permission_name = "payments_view"

    model = Payment

    template_name = "payments/balance_summary.html"

    context_object_name = "payments"

    def get_queryset(self):

        today = timezone.localdate()

        return Payment.objects.filter(
            year=today.year,
            month=today.month
        )

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        payments = context["payments"]

        summary = payments.aggregate(
            total_fee=Sum("monthly_fee"),
            total_paid=Sum("amount_paid"),
            total_balance=Sum("balance"),
        )

        context["total_fee"] = (
            summary["total_fee"] or 0
        )

        context["total_paid"] = (
            summary["total_paid"] or 0
        )

        context["total_balance"] = (
            summary["total_balance"] or 0
        )

        context["paid_count"] = payments.filter(
            status="Paid"
        ).count()

        context["partial_count"] = payments.filter(
            status="Partial"
        ).count()

        context["unpaid_count"] = payments.filter(
            status="Unpaid"
        ).count()

        return context


 
# =========================================================
# STUDENT PAYMENT REPORT
# =========================================================

@login_required
@permission_required("payments_view")
def payment_report(request):

    payments = (
        Payment.objects
        .select_related(
            "student",
            "course",
        )
        .order_by(
            "-year",
            "-month",
            "student__name",
        )
    )

    return render(
        request,
        "payments/payment_report.html",
        {
            "payments": payments,
        }
    )


# =========================================================
# STUDENT PAYMENT REPORT PDF
# =========================================================

@login_required
@permission_required("payments_view")
def payment_report_pdf(request):

    payments = (
        Payment.objects
        .select_related(
            "student",
            "course",
        )
        .order_by(
            "-year",
            "-month",
            "student__name",
        )
    )

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="student_payment_report.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=25,
        leftMargin=25,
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
            "Student Payment Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    data = [
        [
            "ID",
            "Student",
            "Course",
            "Month",
            "Year",
            "Fee",
            "Paid",
            "Balance",
            "Status",
        ]
    ]

    for payment in payments:

        data.append(
            [
                payment.id,
                payment.student.name,
                str(payment.course),
                payment.get_month_display(),
                payment.year,
                f"${payment.monthly_fee}",
                f"${payment.amount_paid}",
                f"${payment.balance}",
                payment.status,
            ]
        )

    table = Table(
        data,
        repeatRows=1,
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
# STUDENT PAYMENT REPORT EXCEL
# =========================================================

@login_required
@permission_required("payments_view")
def payment_report_excel(request):

    payments = (
        Payment.objects
        .select_related(
            "student",
            "course",
        )
        .order_by(
            "-year",
            "-month",
            "student__name",
        )
    )

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Student Payments"

    # Header

    worksheet.append(
        [
            "ID",
            "Student",
            "Course",
            "Month",
            "Year",
            "Monthly Fee",
            "Amount Paid",
            "Balance",
            "Status",
        ]
    )

    # Data

    for payment in payments:

        worksheet.append(
            [
                payment.id,
                payment.student.name,
                str(payment.course),
                payment.get_month_display(),
                payment.year,
                float(payment.monthly_fee),
                float(payment.amount_paid),
                float(payment.balance),
                payment.status,
            ]
        )

    # Header styling

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="212529",
    )

    header_font = Font(
        bold=True,
        color="FFFFFF",
    )

    for cell in worksheet[1]:

        cell.fill = header_fill
        cell.font = header_font

    # Column widths

    worksheet.column_dimensions["A"].width = 10
    worksheet.column_dimensions["B"].width = 25
    worksheet.column_dimensions["C"].width = 25
    worksheet.column_dimensions["D"].width = 15
    worksheet.column_dimensions["E"].width = 10
    worksheet.column_dimensions["F"].width = 18
    worksheet.column_dimensions["G"].width = 18
    worksheet.column_dimensions["H"].width = 15
    worksheet.column_dimensions["I"].width = 15

    # Response

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="student_payment_report.xlsx"'
    )

    workbook.save(response)

    return response