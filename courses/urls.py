from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.CourseListView.as_view(),
        name="course_list"
    ),

    path(
        "add/",
        views.CourseCreateView.as_view(),
        name="course_add"
    ),

    path(
        "<int:pk>/",
        views.CourseDetailView.as_view(),
        name="course_detail"
    ),

    path(
        "<int:pk>/edit/",
        views.CourseUpdateView.as_view(),
        name="course_edit"
    ),

    path(
        "<int:pk>/delete/",
        views.CourseDeleteView.as_view(),
        name="course_delete"
    ),
    path(
    "enroll/<int:student_id>/",
    views.EnrollmentCreateView.as_view(),
    name="enrollment_add"
),
path(
    "enrollment/<int:pk>/edit/",
    views.EnrollmentUpdateView.as_view(),
    name="enrollment_edit"
),
path(
        "report/",
        views.course_report,
        name="course_report"
    ),

    path(
        "report/pdf/",
        views.course_report_pdf,
        name="course_report_pdf"
    ),

    path(
        "report/excel/",
        views.course_report_excel,
        name="course_report_excel"
    ),


]