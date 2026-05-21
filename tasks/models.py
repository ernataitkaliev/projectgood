"""
tasks/models.py
Task and Submission models.

Business rules (enforced in views, but documented here):
- Boss can only assign tasks to Managers
- Manager can only assign tasks to their own Employees
- Employee can only view tasks assigned to them
"""

from django.db import models
from django.conf import settings


class Task(models.Model):
    """
    A task created by Boss (for Manager) or Manager (for Employee).
    Status flows: pending → in_progress → done
    """

    STATUS_PENDING = 'pending'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_DONE = 'done'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Ожидает'),
        (STATUS_IN_PROGRESS, 'В процессе'),
        (STATUS_DONE, 'Выполнено'),
    ]

    title = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')

    # Who created this task (Boss or Manager)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_tasks',   # user.created_tasks.all()
        verbose_name='Создал'
    )

    # Who this task is assigned to (Manager or Employee)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assigned_tasks',  # user.assigned_tasks.all()
        verbose_name='Назначено'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name='Статус'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')

    # Optional deadline
    deadline = models.DateField(null=True, blank=True, verbose_name='Дедлайн')

    def __str__(self):
        return f"{self.title} → {self.assigned_to}"

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        ordering = ['-created_at']


class Submission(models.Model):
    """
    Employee submits their result for a task.
    Can include a text report and/or a file upload.
    """

    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='Задача'
    )

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name='Сотрудник'
    )

    text = models.TextField(blank=True, verbose_name='Текст отчёта')

    # Optional file upload — stored in media/submissions/
    file = models.FileField(
        upload_to='submissions/',
        null=True, blank=True,
        verbose_name='Файл'
    )

    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name='Отправлено')

    def __str__(self):
        return f"Отчёт: {self.task.title} от {self.employee}"

    class Meta:
        verbose_name = 'Отчёт'
        verbose_name_plural = 'Отчёты'
        ordering = ['-submitted_at']
