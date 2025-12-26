from django.db import models
from treebeard.mp_tree import MP_Node


class Department(MP_Node):
    name = models.CharField(max_length=255, unique=True)
    node_order_by = ['name']

    def get_direct_employees_count(self):
        """Возвращает количество сотрудников, непосредственно привязанных к отделу."""
        return self.employees.count()

    def get_total_employees(self):
        """Возвращает общее количество сотрудников в иерархии отдела (включая текущее)."""
        total = self.get_direct_employees_count()
        for child in self.get_children():
            total += child.get_total_employees()
        return total

    def has_child_departments(self):
        """Проверяет, есть ли у отдела дочерние отделы."""
        return self.numchild > 0

    def get_children_with_stats(self):
        """
        Возвращает список дочерних отделов с добавленными атрибутами:
        direct_employees_count, total_employees_count, has_children.
        """
        children = self.get_children()
        for child in children:
            child.direct_employees_count = child.get_direct_employees_count()
            child.total_employees_count = child.get_total_employees()
            child.has_children = child.has_child_departments()
        return list(children)

    def __str__(self):
        return self.name


class Employee(models.Model):
    full_name = models.CharField(max_length=255)
    position = models.CharField(max_length=255)
    hire_date = models.DateField()
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='employees'
    )

    def __str__(self):
        return self.full_name
