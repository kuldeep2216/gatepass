from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import (
    login_view, register_view, dashboard, create_gatepass_ui,
    approve_list, approve_ui, scan_ui, checkout_ui, pass_detail_ui, export_movement_report,
)


urlpatterns = [
    path("login/", login_view, name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("register/", register_view, name="register"),

    path("dashboard/", dashboard, name="dashboard"),
    path("pass/<int:pk>/", pass_detail_ui, name="pass_detail"),
    path("create/", create_gatepass_ui, name="create_gatepass"),

    path("approve/", approve_list, name="approve_list"),
    path("approve/<int:pk>/", approve_ui),

    path("scan/", scan_ui, name="scan"),
    path("checkout/", checkout_ui, name="checkout"),

    path("export/movement/", export_movement_report, name="export_movement"),
]
