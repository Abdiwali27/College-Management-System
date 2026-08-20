from django.urls import path

from . import views


urlpatterns = [

    # =====================================================
    # SALARY LIST
    # =====================================================

    path(
        "",
        views.SalaryListView.as_view(),
        name="salary_list"
    ),

    # =====================================================
    # ADD SALARY
    # =====================================================

    path(
        "add/",
        views.SalaryCreateView.as_view(),
        name="salary_add"
    ),

    # =====================================================
    # SALARY DETAIL
    # =====================================================

    path(
        "<int:pk>/",
        views.SalaryDetailView.as_view(),
        name="salary_detail"
    ),

    # =====================================================
    # EDIT SALARY
    # =====================================================

    path(
        "<int:pk>/edit/",
        views.SalaryUpdateView.as_view(),
        name="salary_edit"
    ),

    # =====================================================
    # DELETE SALARY
    # =====================================================

    path(
        "<int:pk>/delete/",
        views.SalaryDeleteView.as_view(),
        name="salary_delete"
    ),

    # =====================================================
    # TEACHER SALARY HISTORY
    # =====================================================

    path(
        "teacher/<int:teacher_id>/history/",
        views.TeacherSalaryHistoryView.as_view(),
        name="salary_history"
    ),

    # =====================================================
    # OUTSTANDING SALARIES
    # =====================================================

    path(
        "outstanding/",
        views.SalaryOutstandingView.as_view(),
        name="salary_outstanding"
    ),

    # =====================================================
    # SALARY REPORT
    # =====================================================

    path(
        "reports/salaries/",
        views.salary_report,
        name="salary_report"
    ),

    # =====================================================
    # SALARY REPORT PDF
    # =====================================================

    path(
        "reports/salaries/pdf/",
        views.salary_report_pdf,
        name="salary_report_pdf"
    ),

    # =====================================================
    # SALARY REPORT EXCEL
    # =====================================================

    path(
        "reports/salaries/excel/",
        views.salary_report_excel,
        name="salary_report_excel"
    ),

]