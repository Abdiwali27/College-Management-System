from django.urls import path

from . import views


urlpatterns = [

    # =====================================================
    # PAYMENT LIST
    # =====================================================

    path(
        "",
        views.PaymentListView.as_view(),
        name="payment_list"
    ),

    # =====================================================
    # ADD PAYMENT
    # =====================================================

    path(
        "add/",
        views.PaymentCreateView.as_view(),
        name="payment_add"
    ),

    # =====================================================
    # PAYMENT DETAIL
    # =====================================================

    path(
        "<int:pk>/",
        views.PaymentDetailView.as_view(),
        name="payment_detail"
    ),

    # =====================================================
    # EDIT PAYMENT
    # =====================================================

    path(
        "<int:pk>/edit/",
        views.PaymentUpdateView.as_view(),
        name="payment_edit"
    ),

    # =====================================================
    # DELETE PAYMENT
    # =====================================================

    path(
        "<int:pk>/delete/",
        views.PaymentDeleteView.as_view(),
        name="payment_delete"
    ),

    # =====================================================
    # STUDENT PAYMENT HISTORY
    # =====================================================

    path(
        "student/<int:student_id>/history/",
        views.StudentPaymentHistoryView.as_view(),
        name="payment_history"
    ),

    # =====================================================
    # OUTSTANDING FEES
    # =====================================================

    path(
        "outstanding/",
        views.OutstandingFeesView.as_view(),
        name="outstanding_fees"
    ),

    # =====================================================
    # BALANCE SUMMARY
    # =====================================================

    path(
        "balance/",
        views.PaymentBalanceSummaryView.as_view(),
        name="payment_balance"
    ),

    # =====================================================
    # PAYMENT REPORT
    # =====================================================
 
     path(
        "reports/payments/",
        views.payment_report,
        name="payment_report",
    ),

    path(
        "reports/payments/pdf/",
        views.payment_report_pdf,
        name="payment_report_pdf",
    ),

    path(
        "reports/payments/excel/",
        views.payment_report_excel,
        name="payment_report_excel",
    ),
]