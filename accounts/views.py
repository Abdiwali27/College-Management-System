from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)

from .forms import (
    UserCreateForm,
    UserEditForm,
    ProfileForm,
    ChangePasswordForm,
)
from .models import UserProfile

from django.contrib.auth import update_session_auth_hash
from django.db.models import Q
from django.core.paginator import Paginator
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


# =========================================================
# HELPER - CHECK USER PERMISSION
# =========================================================

def has_permission(request, permission_name):

    # User login check
    if not request.user.is_authenticated:
        return False

    # Get profile
    profile = getattr(
        request.user,
        "profile",
        None
    )

    # No profile
    if not profile:
        return False

    # ADMIN has all permissions
    if profile.role == "ADMIN":
        return True

    # Check requested permission
    return getattr(
        profile,
        permission_name,
        False
    )


# =========================================================
# LOGIN
# =========================================================

def login_view(request):

    # If already logged in
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is not None:

            # Django already checks is_active
            login(request, user)

            messages.success(
                request,
                f"Welcome, {user.username}!"
            )

            return redirect("dashboard")

        messages.error(
            request,
            "Username ama password waa khalad.",
        )

    return render(
        request,
        "accounts/login.html",
    )


# =========================================================
# LOGOUT
# =========================================================

@login_required
def logout_view(request):

    logout(request)

    messages.success(
        request,
        "You have been logged out successfully."
    )

    return redirect("login")


# =========================================================
# USER CREATE
# =========================================================

@login_required
def user_create(request):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_add"
    ):

        messages.error(
            request,
            "You do not have permission to add users."
        )

        return redirect("dashboard")

    # =====================================================
    # POST
    # =====================================================

    if request.method == "POST":

        form = UserCreateForm(
            request.POST
        )

        if form.is_valid():

            user = form.save()

            messages.success(
                request,
                f"User '{user.username}' created successfully."
            )

            return redirect(
                "user_list"
            )

    # =====================================================
    # GET
    # =====================================================

    else:

        form = UserCreateForm()

    return render(
        request,
        "accounts/user_form.html",
        {
            "form": form,
            "edit_mode": False,
            "page_title": "Add User",
        },
    )


# =========================================================
# USER LIST
# =========================================================

@login_required
def user_list(request):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_view"
    ):

        messages.error(
            request,
            "You do not have permission to view users."
        )

        return redirect("dashboard")

    # =====================================================
    # SEARCH
    # =====================================================

    search = request.GET.get(
        "search",
        ""
    ).strip()

    users = User.objects.select_related(
        "profile"
    ).order_by(
        "username"
    )

    if search:

        users = users.filter(
            Q(username__icontains=search)
            | Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
            | Q(email__icontains=search)
        )

    # =====================================================
    # PAGINATION
    # =====================================================

    paginator = Paginator(
        users,
        10
    )

    page_number = request.GET.get(
        "page"
    )

    page_obj = paginator.get_page(
        page_number
    )

    # =====================================================
    # CONTEXT
    # =====================================================

    return render(
        request,
        "accounts/user_list.html",
        {
            "users": page_obj,
            "page_obj": page_obj,
            "search": search,
        },
    )


# =========================================================
# USER DETAIL
# =========================================================

@login_required
def user_detail(request, pk):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_view"
    ):

        messages.error(
            request,
            "You do not have permission to view users."
        )

        return redirect("dashboard")

    # =====================================================
    # USER
    # =====================================================

    user_obj = get_object_or_404(
        User.objects.select_related(
            "profile"
        ),
        pk=pk,
    )

    return render(
        request,
        "accounts/user_detail.html",
        {
            "user_obj": user_obj,
        },
    )


# =========================================================
# USER EDIT
# =========================================================

@login_required
def user_edit(request, pk):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_edit"
    ):

        messages.error(
            request,
            "You do not have permission to edit users."
        )

        return redirect("dashboard")

    # =====================================================
    # USER
    # =====================================================

    user_obj = get_object_or_404(
        User,
        pk=pk,
    )

    # =====================================================
    # PREVENT DEACTIVATING YOUR OWN ACCOUNT
    # =====================================================

    if request.method == "POST":

        form = UserEditForm(
            request.POST,
            instance=user_obj,
        )

        if form.is_valid():

            # -------------------------------------------------
            # PREVENT CURRENT USER FROM DEACTIVATING SELF
            # -------------------------------------------------

            is_active = form.cleaned_data.get(
                "is_active"
            )

            if (
                user_obj == request.user
                and not is_active
            ):

                messages.error(
                    request,
                    "You cannot deactivate your own account."
                )

                return render(
                    request,
                    "accounts/user_form.html",
                    {
                        "form": form,
                        "user_obj": user_obj,
                        "edit_mode": True,
                        "page_title": "Edit User",
                    },
                )

            # -------------------------------------------------
            # PREVENT SUPERUSER DEACTIVATION
            # -------------------------------------------------

            if (
                user_obj.is_superuser
                and not is_active
            ):

                messages.error(
                    request,
                    "You cannot deactivate a superuser account."
                )

                return render(
                    request,
                    "accounts/user_form.html",
                    {
                        "form": form,
                        "user_obj": user_obj,
                        "edit_mode": True,
                        "page_title": "Edit User",
                    },
                )

            form.save()

            messages.success(
                request,
                f"User '{user_obj.username}' updated successfully."
            )

            return redirect(
                "user_detail",
                pk=user_obj.pk,
            )

    # =====================================================
    # GET
    # =====================================================

    else:

        form = UserEditForm(
            instance=user_obj,
        )

    return render(
        request,
        "accounts/user_form.html",
        {
            "form": form,
            "user_obj": user_obj,
            "edit_mode": True,
            "page_title": "Edit User",
        },
    )


# =========================================================
# USER DELETE
# =========================================================

@login_required
def user_delete(request, pk):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_delete"
    ):

        messages.error(
            request,
            "You do not have permission to delete users."
        )

        return redirect("dashboard")

    # =====================================================
    # USER
    # =====================================================

    user_obj = get_object_or_404(
        User,
        pk=pk,
    )

    # =====================================================
    # PREVENT SELF DELETE
    # =====================================================

    if user_obj == request.user:

        messages.error(
            request,
            "You cannot delete your own account."
        )

        return redirect(
            "user_list"
        )

    # =====================================================
    # PREVENT SUPERUSER DELETE
    # =====================================================

    if user_obj.is_superuser:

        messages.error(
            request,
            "You cannot delete a superuser account."
        )

        return redirect(
            "user_list"
        )

    # =====================================================
    # POST DELETE
    # =====================================================

    if request.method == "POST":

        username = user_obj.username

        user_obj.delete()

        messages.success(
            request,
            f"User '{username}' deleted successfully."
        )

        return redirect(
            "user_list"
        )

    # =====================================================
    # CONFIRM PAGE
    # =====================================================

    return render(
        request,
        "accounts/user_confirm_delete.html",
        {
            "user_obj": user_obj,
        },
    )


# =========================================================
# PROFILE
# =========================================================

@login_required
def profile_view(request):

    user_obj = request.user

    return render(
        request,
        "accounts/profile.html",
        {
            "user_obj": user_obj,
        }
    )


# =========================================================
# EDIT PROFILE
# =========================================================

@login_required
def profile_edit(request):

    user_obj = request.user

    if request.method == "POST":

        form = ProfileForm(
            request.POST,
            instance=user_obj
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Profile updated successfully."
            )

            return redirect(
                "profile"
            )

    else:

        form = ProfileForm(
            instance=user_obj
        )

    return render(
        request,
        "accounts/profile_form.html",
        {
            "form": form,
            "user_obj": user_obj,
        }
    )


# =========================================================
# CHANGE PASSWORD
# =========================================================

@login_required
def change_password(request):

    if request.method == "POST":

        form = ChangePasswordForm(
            request.user,
            request.POST
        )

        if form.is_valid():

            new_password = form.cleaned_data[
                "new_password"
            ]

            request.user.set_password(
                new_password
            )

            request.user.save()

            update_session_auth_hash(
                request,
                request.user
            )

            messages.success(
                request,
                "Password changed successfully."
            )

            return redirect(
                "profile"
            )

    else:

        form = ChangePasswordForm(
            request.user
        )

    return render(
        request,
        "accounts/change_password.html",
        {
            "form": form,
        }
    )


# =========================================================
# USER MANAGEMENT REPORT
# =========================================================

@login_required
def user_report(request):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_view"
    ):

        messages.error(
            request,
            "You do not have permission to view user reports."
        )

        return redirect("dashboard")

    users = User.objects.select_related(
        "profile"
    ).order_by(
        "username"
    )

    return render(
        request,
        "accounts/user_report.html",
        {
            "users": users,
        },
    )


# =========================================================
# USER MANAGEMENT REPORT PDF
# =========================================================

@login_required
def user_report_pdf(request):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_view"
    ):

        messages.error(
            request,
            "You do not have permission to view user reports."
        )

        return redirect("dashboard")

    # =====================================================
    # USERS
    # =====================================================

    users = User.objects.select_related(
        "profile"
    ).order_by(
        "username"
    )

    # =====================================================
    # RESPONSE
    # =====================================================

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="user_management_report.pdf"'
    )

    # =====================================================
    # DOCUMENT
    # =====================================================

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
            "User Management Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    # =====================================================
    # TABLE HEADER
    # =====================================================

    data = [
        [
            "ID",
            "Username",
            "Name",
            "Email",
            "Role",
            "Status",
        ]
    ]

    # =====================================================
    # TABLE DATA
    # =====================================================

    for user in users:

        profile = getattr(
            user,
            "profile",
            None
        )

        role = (
            profile.get_role_display()
            if profile
            else "No Profile"
        )

        status = (
            "Active"
            if user.is_active
            else "Inactive"
        )

        full_name = (
            f"{user.first_name} "
            f"{user.last_name}"
        ).strip()

        if not full_name:
            full_name = "-"

        data.append(
            [
                user.id,
                user.username,
                full_name,
                user.email or "-",
                role,
                status,
            ]
        )

    # =====================================================
    # TABLE
    # =====================================================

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
# USER MANAGEMENT REPORT EXCEL
# =========================================================

@login_required
def user_report_excel(request):

    # =====================================================
    # PERMISSION
    # =====================================================

    if not has_permission(
        request,
        "users_view"
    ):

        messages.error(
            request,
            "You do not have permission to view user reports."
        )

        return redirect("dashboard")

    # =====================================================
    # USERS
    # =====================================================

    users = User.objects.select_related(
        "profile"
    ).order_by(
        "username"
    )

    # =====================================================
    # WORKBOOK
    # =====================================================

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Users"

    # =====================================================
    # HEADER
    # =====================================================

    worksheet.append(
        [
            "ID",
            "Username",
            "First Name",
            "Last Name",
            "Email",
            "Role",
            "Status",
            "Date Joined",
        ]
    )

    # =====================================================
    # DATA
    # =====================================================

    for user in users:

        profile = getattr(
            user,
            "profile",
            None
        )

        role = (
            profile.get_role_display()
            if profile
            else "No Profile"
        )

        status = (
            "Active"
            if user.is_active
            else "Inactive"
        )

        worksheet.append(
            [
                user.id,
                user.username,
                user.first_name,
                user.last_name,
                user.email,
                role,
                status,
                user.date_joined.strftime(
                    "%Y-%m-%d"
                ),
            ]
        )

    # =====================================================
    # HEADER STYLE
    # =====================================================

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

    # =====================================================
    # COLUMN WIDTHS
    # =====================================================

    worksheet.column_dimensions["A"].width = 10
    worksheet.column_dimensions["B"].width = 20
    worksheet.column_dimensions["C"].width = 20
    worksheet.column_dimensions["D"].width = 20
    worksheet.column_dimensions["E"].width = 35
    worksheet.column_dimensions["F"].width = 15
    worksheet.column_dimensions["G"].width = 15
    worksheet.column_dimensions["H"].width = 20

    # =====================================================
    # RESPONSE
    # =====================================================

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="user_management_report.xlsx"'
    )

    workbook.save(response)

    return response