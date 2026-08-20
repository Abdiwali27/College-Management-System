from django.urls import path
from . import views


from .views import (
    login_view,
    logout_view,
    user_create,
    user_list,
    user_detail,
    user_edit,
    user_delete,
)


urlpatterns = [

    # =====================================================
    # LOGIN / LOGOUT
    # =====================================================

    path(
        "login/",
        login_view,
        name="login",
    ),

    path(
        "logout/",
        logout_view,
        name="logout",
    ),


    # =====================================================
    # USER MANAGEMENT
    # =====================================================

    # User List
    path(
        "users/",
        user_list,
        name="user_list",
    ),

    # Add User
    path(
        "users/add/",
        user_create,
        name="user_add",
    ),

    # User Detail
    path(
        "users/<int:pk>/",
        user_detail,
        name="user_detail",
    ),

    # Edit User
    path(
        "users/<int:pk>/edit/",
        user_edit,
        name="user_edit",
    ),

    # Delete User
    path(
        "users/<int:pk>/delete/",
        user_delete,
        name="user_delete",
    ),
    path(
    "profile/",
    views.profile_view,
    name="profile"
),

path(
    "profile/edit/",
    views.profile_edit,
    name="profile_edit"
),

path(
    "profile/change-password/",
    views.change_password,
    name="change_password"
),
# =====================================================
# USER REPORTS
# =====================================================

path(
    "reports/users/",
    views.user_report,
    name="user_report"
),

path(
    "reports/users/pdf/",
    views.user_report_pdf,
    name="user_report_pdf"
),

path(
    "reports/users/excel/",
    views.user_report_excel,
    name="user_report_excel"
),
]

