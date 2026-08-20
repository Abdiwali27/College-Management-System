from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def permission_required(permission):
    """
    Check whether the logged-in user has the requested permission.

    ADMIN users always have full access.
    """

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            # ==========================================
            # LOGIN CHECK
            # ==========================================

            if not request.user.is_authenticated:
                return redirect("login")

            # ==========================================
            # GET USER PROFILE
            # ==========================================

            profile = getattr(
                request.user,
                "profile",
                None
            )

            # ==========================================
            # ADMIN
            # ==========================================

            if profile and profile.role == "ADMIN":
                return view_func(
                    request,
                    *args,
                    **kwargs
                )

            # ==========================================
            # PERMISSION CHECK
            # ==========================================

            if profile and getattr(
                profile,
                permission,
                False
            ):
                return view_func(
                    request,
                    *args,
                    **kwargs
                )

            # ==========================================
            # ACCESS DENIED
            # ==========================================

            messages.error(
                request,
                "You do not have permission to access this page."
            )

            return redirect("dashboard")

        return wrapper

    return decorator