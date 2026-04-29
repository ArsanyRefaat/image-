from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views
from . import auth_views

urlpatterns = [
    # Auth
    path("auth/register/", auth_views.RegisterView.as_view(), name="auth-register"),
    path("auth/login/", auth_views.LoginView.as_view(), name="auth-login"),
    path("auth/logout/", auth_views.LogoutView.as_view(), name="auth-logout"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/me/", auth_views.MeView.as_view(), name="auth-me"),

    # Analyses
    path("analyses/", views.SkinAnalysisListCreateView.as_view(), name="analysis-list-create"),
    path("analyses/<int:pk>/", views.SkinAnalysisDetailView.as_view(), name="analysis-detail"),
    path("products/", views.ProductListView.as_view(), name="product-list"),
    path("products/<int:pk>/", views.ProductDetailView.as_view(), name="product-detail"),
    path("history/", views.AnalysisHistoryView.as_view(), name="analysis-history"),
]
