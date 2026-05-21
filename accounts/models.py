"""
accounts/models.py
Custom User model with role-based hierarchy.

Hierarchy:
  Boss → Manager → Employee

Each Manager has a FK to their Boss.
Each Employee has a FK to their Manager.
Boss field on Employee can be left null (we infer boss via manager.boss).
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Extended Django User with role and hierarchy fields.
    We use AbstractUser to keep all built-in auth features (password hashing, sessions etc.)
    """

    # Role choices — stored as short strings in DB
    BOSS = 'boss'
    MANAGER = 'manager'
    EMPLOYEE = 'employee'

    ROLE_CHOICES = [
        (BOSS, 'Руководитель'),
        (MANAGER, 'Менеджер'),
        (EMPLOYEE, 'Сотрудник'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=EMPLOYEE,
        verbose_name='Роль'
    )

    # Manager belongs to one Boss (nullable for Boss users)
    boss = models.ForeignKey(
        'self',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='managers',       # boss.managers.all() → all managers under this boss
        verbose_name='Руководитель',
        limit_choices_to={'role': BOSS}
    )

    # Employee belongs to one Manager (nullable for Boss/Manager users)
    manager = models.ForeignKey(
        'self',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='employees',      # manager.employees.all() → all employees under this manager
        verbose_name='Менеджер',
        limit_choices_to={'role': MANAGER}
    )

    # --- Helper properties for cleaner template/view logic ---

    @property
    def is_boss(self):
        return self.role == self.BOSS

    @property
    def is_manager(self):
        return self.role == self.MANAGER

    @property
    def is_employee(self):
        return self.role == self.EMPLOYEE

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
