"""
accounts/views.py
Handles login and logout only.
Django's built-in LoginView is used with a custom template.
"""

from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy


class CustomLoginView(LoginView):
    """
    Uses Django's built-in LoginView.
    We just point it to our custom template.
    """
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True  # If already logged in, redirect to dashboard


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('login')
