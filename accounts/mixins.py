from django.contrib import messages
from django.shortcuts import redirect


class PermissionRequiredMixin:

    permission_name = None

    def dispatch(self, request, *args, **kwargs):

        # ==========================================
        # LOGIN CHECK
        # ==========================================

        if not request.user.is_authenticated:

            return redirect("login")

        # ==========================================
        # USER PROFILE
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

            return super().dispatch(
                request,
                *args,
                **kwargs
            )

        # ==========================================
        # PERMISSION CHECK
        # ==========================================

        if (
            profile
            and self.permission_name
            and getattr(
                profile,
                self.permission_name,
                False
            )
        ):

            return super().dispatch(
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