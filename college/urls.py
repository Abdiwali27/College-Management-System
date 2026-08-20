from django.contrib import admin
from django.urls import path, include

urlpatterns = [

    path("admin/", admin.site.urls),
    path("students/", include("students.urls")),
    path("accounts/", include("accounts.urls")),
    path("teachers/",include("teachers.urls")),
    path("courses/",include("courses.urls")),
    path("payments/",include("payments.urls")
),
path("salaries/",include("salaries.urls")),
 path(
        "exams/",
        include("exam_app.urls")
    ),

path(
        "reports/",
        include("reports.urls")
    ),


]
handler404 = "college.views.custom_404"

handler500 = "college.views.custom_500"