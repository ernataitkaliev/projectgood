"""
Main URL configuration for projectnew project.
Connects accounts (login/logout) and tasks (main logic) apps.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),   # Login, logout
    path('tasks/', include('tasks.urls')),          # All task views
    path('', lambda request: redirect('tasks/dashboard/')),  # Root redirect
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
