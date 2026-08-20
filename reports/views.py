from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.views import has_permission


# =========================================================
# REPORT DASHBOARD
# =========================================================

@login_required
def report_dashboard(request):

    if not has_permission(
        request,
        "reports_view"
    ):

        return render(
            request,
            "403.html",
            status=403
        )

    return render(
        request,
        "reports/report_dashboard.html"
    )


