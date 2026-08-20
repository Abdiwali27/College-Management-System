from django.urls import path
from . import views


urlpatterns = [

    path(
        "",
        views.teacher_list,
        name="teacher_list"
    ),

    path(
        "add/",
        views.TeacherCreateView.as_view(),
        name="teacher_add"
    ),

    path(
        "<int:pk>/",
        views.teacher_detail,
        name="teacher_detail"
    ),
    path(
    "<int:pk>/edit/",
    views.TeacherUpdateView.as_view(),
    name="teacher_edit"
),
path(
    "<int:pk>/delete/",
    views.TeacherDeleteView.as_view(),
    name="teacher_delete"
),
 path(
        "report/",
        views.teacher_report,
        name="teacher_report"
    ),

    path(
        "report/pdf/",
        views.teacher_report_pdf,
        name="teacher_report_pdf"
    ),

    path(
        "report/excel/",
        views.teacher_report_excel,
        name="teacher_report_excel"
    ),

]