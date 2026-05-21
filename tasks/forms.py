"""
tasks/forms.py
Forms for creating tasks and submitting results.
Assignee choices are filtered dynamically based on the creator's role.
"""

from django import forms
from .models import Task, Submission
from accounts.models import User


class BossTaskForm(forms.ModelForm):
    """
    Boss creates a task — can only assign to their Managers.
    The queryset is set dynamically in the view.
    """

    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'deadline']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название задачи'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'assigned_to': 'Назначить менеджеру',
            'deadline': 'Дедлайн (необязательно)',
        }

    def __init__(self, *args, boss=None, **kwargs):
        super().__init__(*args, **kwargs)
        if boss:
            # Boss can only assign tasks to managers who belong to them
            self.fields['assigned_to'].queryset = User.objects.filter(
                role=User.MANAGER,
                boss=boss
            )


class ManagerTaskForm(forms.ModelForm):
    """
    Manager creates a task — can only assign to their own Employees.
    """

    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'deadline']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название задачи'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'assigned_to': 'Назначить сотруднику',
            'deadline': 'Дедлайн (необязательно)',
        }

    def __init__(self, *args, manager=None, **kwargs):
        super().__init__(*args, **kwargs)
        if manager:
            # Manager can only assign to employees under them
            self.fields['assigned_to'].queryset = User.objects.filter(
                role=User.EMPLOYEE,
                manager=manager
            )


class SubmissionForm(forms.ModelForm):
    """
    Employee submits result — text and/or file.
    """

    class Meta:
        model = Submission
        fields = ['text', 'file']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Опишите выполненную работу...'
            }),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'text': 'Текст отчёта',
            'file': 'Прикрепить файл (необязательно)',
        }


class TaskStatusForm(forms.ModelForm):
    """
    Simple form to update task status.
    Used by Manager (and Employee for their own tasks).
    """

    class Meta:
        model = Task
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'status': 'Статус задачи',
        }
