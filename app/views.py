from django.shortcuts import render
from .models import Department, Employee


def departments(request):
    # Получаем корневое подразделение
    try:
        root_department = Department.objects.prefetch_related('employees').get(name='Главный отдел')
    except Department.DoesNotExist:
        # Лёгкая заглушка без лямбд и вложенных классов
        from types import SimpleNamespace

        root_department = SimpleNamespace(
            name='Главный отдел',
            has_children=False,
            get_total_employees=lambda: 0,
            get_direct_employees_count=lambda: 0,
            employees=SimpleNamespace(all=lambda: [], count=lambda: 0)
        )

    # Рекурсивно собираем структуру дерева
    def serialize_department_node(node):
        return {
            'id': node.id,
            'name': node.name,
            'direct_employees_count': node.get_direct_employees_count(),
            'total_employees_count': node.get_total_employees(),
            'has_children': node.has_child_departments(),
            'children': [serialize_department_node(child) for child in node.get_children()],
            'employees': list(node.employees.all()),
        }


    # Формируем список дочерних узлов
    children = [serialize_department_node(child) for child in root_department.get_children()]
    root_department.has_children = bool(children)

    # Все сотрудники
    all_employees = Employee.objects.select_related('department').all()

    context = {
        'root_department': root_department,
        'total_employees_count': root_department.get_total_employees(),
        'children': children,
        'all_employees': all_employees,
    }
    return render(request, 'app/departments.html', context)
