from django.urls import path
from . import views


from .views import (
    ExamListView,
    ExamDetailView,
    ExamCreateView,
    ExamUpdateView,
    ExamDeleteView,
    StudentPerformanceView,
    exam_report,
    exam_report_pdf,
    exam_report_excel,
)
 

urlpatterns = [

    # =====================================================
    # EXAM RESULT LIST
    # =====================================================

    path(
        "",
        ExamListView.as_view(),
        name="exam_list"
    ),

    # =====================================================
    # ADD EXAM RESULT
    # =====================================================

    path(
        "add/",
        ExamCreateView.as_view(),
        name="exam_add"
    ),

    # =====================================================
    # EXAM RESULT DETAIL
    # =====================================================

    path(
        "<int:pk>/",
        ExamDetailView.as_view(),
        name="exam_detail"
    ),

    # =====================================================
    # EDIT EXAM RESULT
    # =====================================================

    path(
        "<int:pk>/edit/",
        ExamUpdateView.as_view(),
        name="exam_edit"
    ),

    # =====================================================
    # DELETE EXAM RESULT
    # =====================================================

    path(
        "<int:pk>/delete/",
        ExamDeleteView.as_view(),
        name="exam_delete"
    ),

    # =====================================================
    # STUDENT PERFORMANCE
    # =====================================================

    path(
        "student/<int:pk>/performance/",
        StudentPerformanceView.as_view(),
        name="student_performance"
    ),
      
     path(
        "reports/exams/",
        exam_report,
        name="exam_report",
    ),

    path(
        "reports/exams/pdf/",
        exam_report_pdf,
        name="exam_report_pdf",
    ),

    path(
        "reports/exams/excel/",
        exam_report_excel,
        name="exam_report_excel",
    ),
    

]