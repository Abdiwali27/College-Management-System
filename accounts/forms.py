from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import password_validation

from .models import UserProfile


# ============================================================
# PERMISSION GROUPS
# ============================================================

PERMISSION_GROUPS = {

    "students": [
        "students_view",
        "students_add",
        "students_edit",
        "students_delete",
    ],

    "teachers": [
        "teachers_view",
        "teachers_add",
        "teachers_edit",
        "teachers_delete",
    ],

    "courses": [
        "courses_view",
        "courses_add",
        "courses_edit",
        "courses_delete",
    ],

    "exams": [
        "exams_view",
        "exams_add",
        "exams_edit",
        "exams_delete",
    ],

    "payments": [
        "payments_view",
        "payments_add",
        "payments_edit",
        "payments_delete",
    ],

    "salaries": [
        "salaries_view",
        "salaries_add",
        "salaries_edit",
        "salaries_delete",
    ],

    "users": [
        "users_view",
        "users_add",
        "users_edit",
        "users_delete",
    ],

    # ========================================================
    # REPORTS
    # ========================================================

    "reports": [
        "reports_view",
    ],
}


# ============================================================
# ALL PERMISSION FIELDS
# ============================================================

ALL_PERMISSION_FIELDS = [
    permission
    for permissions in PERMISSION_GROUPS.values()
    for permission in permissions
]


# ============================================================
# USER CREATE FORM
# ============================================================

class UserCreateForm(forms.ModelForm):

    # ========================================================
    # PASSWORD
    # ========================================================

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter password",
            }
        ),
    )

    confirm_password = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Confirm password",
            }
        ),
    )

    # ========================================================
    # ROLE
    # ========================================================

    role = forms.ChoiceField(
        label="Role",
        choices=UserProfile.ROLE_CHOICES,
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    # ========================================================
    # ACTIVE / INACTIVE
    # ========================================================

    is_active = forms.BooleanField(
        required=False,
        initial=True,
        label="Active User",
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input",
            }
        ),
    )

    class Meta:

        model = User

        fields = [
            "username",
            "first_name",
            "last_name",
        ]

        widgets = {

            "username": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter username",
                }
            ),

            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter first name",
                }
            ),

            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter last name",
                }
            ),
        }

    # ========================================================
    # INIT
    # ========================================================

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # ----------------------------------------------------
        # CREATE PERMISSION CHECKBOXES
        # ----------------------------------------------------

        for field_name in ALL_PERMISSION_FIELDS:

            self.fields[field_name] = forms.BooleanField(
                required=False,
                label=self.get_permission_label(
                    field_name
                ),
                widget=forms.CheckboxInput(
                    attrs={
                        "class": (
                            "form-check-input "
                            "permission-checkbox"
                        ),
                    }
                ),
            )

    # ========================================================
    # PERMISSION LABEL
    # ========================================================

    @staticmethod
    def get_permission_label(field_name):

        labels = {

            # Students
            "students_view": "View Students",
            "students_add": "Add Students",
            "students_edit": "Edit Students",
            "students_delete": "Delete Students",

            # Teachers
            "teachers_view": "View Teachers",
            "teachers_add": "Add Teachers",
            "teachers_edit": "Edit Teachers",
            "teachers_delete": "Delete Teachers",

            # Courses
            "courses_view": "View Courses",
            "courses_add": "Add Courses",
            "courses_edit": "Edit Courses",
            "courses_delete": "Delete Courses",

            # Exams
            "exams_view": "View Exams",
            "exams_add": "Add Exams",
            "exams_edit": "Edit Exams",
            "exams_delete": "Delete Exams",

            # Payments
            "payments_view": "View Payments",
            "payments_add": "Add Payments",
            "payments_edit": "Edit Payments",
            "payments_delete": "Delete Payments",

            # Salaries
            "salaries_view": "View Salaries",
            "salaries_add": "Add Salaries",
            "salaries_edit": "Edit Salaries",
            "salaries_delete": "Delete Salaries",

            # Users
            "users_view": "View Users",
            "users_add": "Add Users",
            "users_edit": "Edit Users",
            "users_delete": "Delete Users",

            # Reports
            "reports_view": "View Reports",
        }

        return labels.get(
            field_name,
            field_name.replace(
                "_",
                " "
            ).title()
        )

    # ========================================================
    # USERNAME VALIDATION
    # ========================================================

    def clean_username(self):

        username = self.cleaned_data["username"]

        if User.objects.filter(
            username=username
        ).exists():

            raise forms.ValidationError(
                "This username already exists."
            )

        return username

    # ========================================================
    # FORM VALIDATION
    # ========================================================

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get(
            "password"
        )

        confirm_password = cleaned_data.get(
            "confirm_password"
        )

        # ----------------------------------------------------
        # PASSWORD MATCH
        # ----------------------------------------------------

        if password and confirm_password:

            if password != confirm_password:

                raise forms.ValidationError(
                    "Passwords do not match."
                )

        # ----------------------------------------------------
        # PASSWORD VALIDATION
        # ----------------------------------------------------

        if password:

            try:

                password_validation.validate_password(
                    password
                )

            except forms.ValidationError as error:

                self.add_error(
                    "password",
                    error
                )

        return cleaned_data

    # ========================================================
    # SAVE
    # ========================================================

    def save(self, commit=True):

        user = super().save(
            commit=False
        )

        password = self.cleaned_data[
            "password"
        ]

        # ----------------------------------------------------
        # PASSWORD
        # ----------------------------------------------------

        user.set_password(password)

        # ----------------------------------------------------
        # ACTIVE / INACTIVE
        # ----------------------------------------------------

        user.is_active = self.cleaned_data.get(
            "is_active",
            True
        )

        if commit:

            user.save()

            # ------------------------------------------------
            # CREATE PROFILE
            # ------------------------------------------------

            profile = UserProfile.objects.create(
                user=user,
                role=self.cleaned_data[
                    "role"
                ],
            )

            # ------------------------------------------------
            # SAVE PERMISSIONS
            # ------------------------------------------------

            for field_name in ALL_PERMISSION_FIELDS:

                setattr(
                    profile,
                    field_name,
                    self.cleaned_data.get(
                        field_name,
                        False
                    ),
                )

            profile.save()

        return user


# ============================================================
# USER EDIT FORM
# ============================================================

class UserEditForm(forms.ModelForm):

    # ========================================================
    # PASSWORD
    # ========================================================

    password = forms.CharField(
        required=False,
        label="New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": (
                    "Leave blank to keep current password"
                ),
            }
        ),
    )

    confirm_password = forms.CharField(
        required=False,
        label="Confirm New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Confirm new password",
            }
        ),
    )

    # ========================================================
    # ROLE
    # ========================================================

    role = forms.ChoiceField(
        label="Role",
        choices=UserProfile.ROLE_CHOICES,
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    # ========================================================
    # ACTIVE / INACTIVE
    # ========================================================

    is_active = forms.BooleanField(
        required=False,
        label="Active User",
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input",
            }
        ),
    )

    class Meta:

        model = User

        fields = [
            "username",
            "first_name",
            "last_name",
        ]

        widgets = {

            "username": forms.TextInput(
                attrs={
                    "class": "form-control",
                }
            ),

            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                }
            ),

            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                }
            ),
        }

    # ========================================================
    # INIT
    # ========================================================

    def __init__(self, *args, **kwargs):

        super().__init__(
            *args,
            **kwargs
        )

        profile = getattr(
            self.instance,
            "profile",
            None
        )

        # ----------------------------------------------------
        # ROLE
        # ----------------------------------------------------

        if profile:

            self.fields["role"].initial = (
                profile.role
            )

        # ----------------------------------------------------
        # ACTIVE / INACTIVE
        # ----------------------------------------------------

        self.fields["is_active"].initial = (
            self.instance.is_active
        )

        # ----------------------------------------------------
        # PERMISSION CHECKBOXES
        # ----------------------------------------------------

        for field_name in ALL_PERMISSION_FIELDS:

            self.fields[field_name] = forms.BooleanField(
                required=False,
                label=UserCreateForm.get_permission_label(
                    field_name
                ),
                widget=forms.CheckboxInput(
                    attrs={
                        "class": (
                            "form-check-input "
                            "permission-checkbox"
                        ),
                    }
                ),
            )

            # ----------------------------------------------
            # LOAD EXISTING PERMISSION
            # ----------------------------------------------

            if profile:

                self.fields[field_name].initial = getattr(
                    profile,
                    field_name,
                    False
                )

    # ========================================================
    # USERNAME VALIDATION
    # ========================================================

    def clean_username(self):

        username = self.cleaned_data[
            "username"
        ]

        if User.objects.filter(
            username=username
        ).exclude(
            pk=self.instance.pk
        ).exists():

            raise forms.ValidationError(
                "This username already exists."
            )

        return username

    # ========================================================
    # FORM VALIDATION
    # ========================================================

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get(
            "password"
        )

        confirm_password = cleaned_data.get(
            "confirm_password"
        )

        # ----------------------------------------------------
        # PASSWORD MATCH
        # ----------------------------------------------------

        if password or confirm_password:

            if password != confirm_password:

                raise forms.ValidationError(
                    "Passwords do not match."
                )

        # ----------------------------------------------------
        # PASSWORD VALIDATION
        # ----------------------------------------------------

        if password:

            try:

                password_validation.validate_password(
                    password,
                    self.instance
                )

            except forms.ValidationError as error:

                self.add_error(
                    "password",
                    error
                )

        return cleaned_data

    # ========================================================
    # SAVE
    # ========================================================

    def save(self, commit=True):

        user = super().save(
            commit=False
        )

        password = self.cleaned_data.get(
            "password"
        )

        # ----------------------------------------------------
        # UPDATE PASSWORD
        # ----------------------------------------------------

        if password:

            user.set_password(password)

        # ----------------------------------------------------
        # ACTIVE / INACTIVE
        # ----------------------------------------------------

        user.is_active = self.cleaned_data.get(
            "is_active",
            False
        )

        if commit:

            user.save()

            # ------------------------------------------------
            # GET OR CREATE PROFILE
            # ------------------------------------------------

            profile, created = (
                UserProfile.objects.get_or_create(
                    user=user
                )
            )

            # ------------------------------------------------
            # ROLE
            # ------------------------------------------------

            profile.role = self.cleaned_data[
                "role"
            ]

            # ------------------------------------------------
            # UPDATE PERMISSIONS
            # ------------------------------------------------

            for field_name in ALL_PERMISSION_FIELDS:

                setattr(
                    profile,
                    field_name,
                    self.cleaned_data.get(
                        field_name,
                        False
                    )
                )

            profile.save()

        return user


# ============================================================
# PROFILE FORM
# ============================================================

class ProfileForm(forms.ModelForm):

    class Meta:

        model = User

        fields = [
            "first_name",
            "last_name",
        ]

        widgets = {

            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter first name",
                }
            ),

            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter last name",
                }
            ),
        }


# ============================================================
# CHANGE PASSWORD FORM
# ============================================================

class ChangePasswordForm(forms.Form):

    current_password = forms.CharField(
        required=False,
        label="Current Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": (
                    "Enter your current password"
                ),
            }
        ),
    )

    new_password = forms.CharField(
        required=True,
        label="New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter new password",
            }
        ),
    )

    confirm_password = forms.CharField(
        required=True,
        label="Confirm New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": (
                    "Confirm new password"
                ),
            }
        ),
    )

    # ========================================================
    # INIT
    # ========================================================

    def __init__(
        self,
        user,
        *args,
        **kwargs
    ):

        super().__init__(
            *args,
            **kwargs
        )

        self.user = user

        # ----------------------------------------------------
        # CHECK ADMIN
        # ----------------------------------------------------

        is_admin = False

        if hasattr(
            user,
            "profile"
        ):

            is_admin = (
                user.profile.role == "ADMIN"
            )

        # Django superuser sidoo kale Admin
        if user.is_superuser:

            is_admin = True

        # ----------------------------------------------------
        # ADMIN CURRENT PASSWORD UMA BAAHNA
        # ----------------------------------------------------

        if is_admin:

            self.fields[
                "current_password"
            ].required = False

            self.fields[
                "current_password"
            ].widget = forms.HiddenInput()

        else:

            self.fields[
                "current_password"
            ].required = True

    # ========================================================
    # VALIDATION
    # ========================================================

    def clean(self):

        cleaned_data = super().clean()

        current_password = cleaned_data.get(
            "current_password"
        )

        new_password = cleaned_data.get(
            "new_password"
        )

        confirm_password = cleaned_data.get(
            "confirm_password"
        )

        # ----------------------------------------------------
        # CHECK ADMIN
        # ----------------------------------------------------

        is_admin = False

        if hasattr(
            self.user,
            "profile"
        ):

            is_admin = (
                self.user.profile.role == "ADMIN"
            )

        if self.user.is_superuser:

            is_admin = True

        # ----------------------------------------------------
        # CURRENT PASSWORD
        # ----------------------------------------------------

        if not is_admin:

            if current_password:

                if not self.user.check_password(
                    current_password
                ):

                    self.add_error(
                        "current_password",
                        "Current password is incorrect."
                    )

        # ----------------------------------------------------
        # PASSWORD MATCH
        # ----------------------------------------------------

        if new_password and confirm_password:

            if new_password != confirm_password:

                self.add_error(
                    "confirm_password",
                    "New passwords do not match."
                )

        # ----------------------------------------------------
        # DJANGO PASSWORD VALIDATION
        # ----------------------------------------------------

        if new_password:

            try:

                password_validation.validate_password(
                    new_password,
                    self.user
                )

            except forms.ValidationError as error:

                self.add_error(
                    "new_password",
                    error
                )

        return cleaned_data