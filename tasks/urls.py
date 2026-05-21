"""
tasks/urls.py
URL patterns for all task-related views.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Dashboard — smart page, different content per role
    path('dashboard/', views.dashboard, name='dashboard'),

    # Task list with optional ?status= filter
    path('', views.task_list, name='task_list'),

    # Task detail
    path('<int:pk>/', views.task_detail, name='task_detail'),

    # Create task — separate views for Boss and Manager
    path('create/boss/', views.create_task_boss, name='create_task_boss'),
    path('create/manager/', views.create_task_manager, name='create_task_manager'),

    # Employee submits result
    path('<int:pk>/submit/', views.submit_result, name='submit_result'),

    # Update task status (Boss, Manager, or Employee)
    path('<int:pk>/status/', views.update_task_status, name='update_task_status'),
]
