"""
seed_data.py — Run this after migrations to create demo users.

Usage:
    python manage.py shell < seed_data.py
    
Or run directly:
    python seed_data.py

Creates:
    boss1      / pass1234   (Руководитель)
    manager1   / pass1234   (Менеджер — under boss1)
    manager2   / pass1234   (Менеджер — under boss1)
    employee1  / pass1234   (Сотрудник — under manager1)
    employee2  / pass1234   (Сотрудник — under manager1)
    employee3  / pass1234   (Сотрудник — under manager2)
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'projectnew.settings')
django.setup()

from accounts.models import User
from tasks.models import Task

print("Creating demo users...")

# Boss
boss, _ = User.objects.get_or_create(username='boss1', defaults={
    'first_name': 'Алибек', 'last_name': 'Сейткали',
    'role': User.BOSS, 'email': 'boss@example.com'
})
boss.set_password('pass1234')
boss.save()

# Managers
m1, _ = User.objects.get_or_create(username='manager1', defaults={
    'first_name': 'Айгуль', 'last_name': 'Нурова',
    'role': User.MANAGER, 'boss': boss
})
m1.set_password('pass1234')
m1.boss = boss
m1.save()

m2, _ = User.objects.get_or_create(username='manager2', defaults={
    'first_name': 'Данияр', 'last_name': 'Касымов',
    'role': User.MANAGER, 'boss': boss
})
m2.set_password('pass1234')
m2.boss = boss
m2.save()

# Employees
for username, first, last, mgr in [
    ('employee1', 'Жанар', 'Омарова', m1),
    ('employee2', 'Бекзат', 'Ахметов', m1),
    ('employee3', 'Сабина', 'Тулегенова', m2),
]:
    emp, _ = User.objects.get_or_create(username=username, defaults={
        'first_name': first, 'last_name': last,
        'role': User.EMPLOYEE, 'manager': mgr
    })
    emp.set_password('pass1234')
    emp.manager = mgr
    emp.save()

print("Creating demo tasks...")

# Boss creates task for manager1
t1, _ = Task.objects.get_or_create(title='Подготовить отчёт за квартал', defaults={
    'description': 'Собрать все показатели команды и подготовить сводный отчёт.',
    'created_by': boss,
    'assigned_to': m1,
    'status': Task.STATUS_PENDING,
})

# Manager1 creates task for employee1
t2, _ = Task.objects.get_or_create(title='Обновить базу клиентов', defaults={
    'description': 'Проверить и обновить контактные данные всех клиентов за последний месяц.',
    'created_by': m1,
    'assigned_to': User.objects.get(username='employee1'),
    'status': Task.STATUS_IN_PROGRESS,
})

print("\n✅ Готово! Демо-данные созданы.")
print("\nЛогины для входа (пароль для всех: pass1234):")
print("  boss1      — Руководитель")
print("  manager1   — Менеджер (под boss1)")
print("  manager2   — Менеджер (под boss1)")
print("  employee1  — Сотрудник (под manager1)")
print("  employee2  — Сотрудник (под manager1)")
print("  employee3  — Сотрудник (под manager2)")
