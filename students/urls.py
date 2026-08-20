from django.urls import path
from . import views

urlpatterns = [

    # Dashboard
    path(
        "",
        views.dashboard,
        name="dashboard"
    ),

    # Student List
    path(
        "list/",
        views.StudentListView.as_view(),
        name="student_list"
    ),

    # Student Detail
    path(
        "<int:pk>/",
        views.StudentDetailView.as_view(),
        name="student_detail"
    ),

    # Add Student
    path(
        "add/",
        views.StudentCreateView.as_view(),
        name="student_add"
    ),

    # Edit Student
    path(
        "<int:pk>/edit/",
        views.StudentUpdateView.as_view(),
        name="student_edit"
    ),

    # Delete Student
    path(
        "<int:pk>/delete/",
        views.StudentDeleteView.as_view(),
        name="student_delete"
    ),

    # Test Error
    path(
        "test-error/",
        views.test_error,
        name="test_error"
    ),
    path(
        "report/",
        views.student_report,
        name="student_report",
    ),

    path(
        "report/pdf/",
        views.student_report_pdf,
        name="student_report_pdf",
    ),

    path(
        "report/excel/",
        views.student_report_excel,
        name="student_report_excel",
    ),

]