"""
Management command to generate department hierarchy and employees.

This command creates:
- 1 main department
- 5 levels of hierarchy with 5 departments at each level (25 departments total)
- 50,000 employees distributed across all departments

Usage:
    python manage.py generate_departments
"""

import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from app.models import Department, Employee


class Command(BaseCommand):
    help = 'Generate department hierarchy and employees'

    def add_arguments(self, parser):
        parser.add_argument(
            '--employees',
            type=int,
            default=50000,
            help='Number of employees to generate (default: 50000)'
        )
        parser.add_argument(
            '--levels',
            type=int,
            default=5,
            help='Number of hierarchy levels (default: 5)'
        )
        parser.add_argument(
            '--departments-per-level',
            type=int,
            default=5,
            help='Number of departments per level (default: 5)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before generating new data'
        )

    def handle(self, *args, **options):
        num_employees = options['employees']
        num_levels = options['levels']
        departments_per_level = options['departments_per_level']
        clear_data = options['clear']

        if clear_data:
            self.stdout.write('Clearing existing data...')
            Employee.objects.all().delete()
            Department.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared'))

        self.stdout.write(f'Generating data with {num_levels} levels and {departments_per_level} departments per level...')

        # Создаем главный отдел
        main_department = Department.add_root(name='Главный отдел')
        self.stdout.write(f'Created main department: {main_department.name}')

        # Создаем иерархию отделов
        departments = [[main_department]]
        
        for level in range(1, num_levels + 1):
            level_departments = []
            for i in range(departments_per_level):
                parent = random.choice(departments[level - 1])
                name = f'Уровень {level} Отдел {i + 1}'
                # Создаем дочерний узел через родительский узел
                dept = parent.add_child(name=name)
                level_departments.append(dept)
            
            departments.append(level_departments)
            self.stdout.write(f'Created {len(level_departments)} departments at level {level}')

        # Генерируем данные для сотрудников
        positions = [
            'Менеджер', 'Инженер', 'Аналитик', 'Разработчик', 
            'Тестировщик', 'Дизайнер', 'Администратор', 'Специалист'
        ]
        
        first_names = ['Иван', 'Петр', 'Сергей', 'Александр', 'Дмитрий', 
                      'Андрей', 'Алексей', 'Евгений', 'Владимир', 'Николай']
        last_names = ['Иванов', 'Петров', 'Сидоров', 'Смирнов', 'Кузнецов', 
                     'Попов', 'Васильев', 'Морозов', 'Федоров', 'Михайлов']
        patronymics = ['Иванович', 'Петрович', 'Сергеевич', 'Александрович', 'Дмитриевич', 
                      'Андреевич', 'Алексеевич', 'Евгеньевич', 'Владимирович', 'Николаевич']

        # Создаем сотрудников
        created_employees = 0
        
        for i in range(num_employees):
            # Генерируем данные сотрудника
            full_name = f'{random.choice(last_names)} {random.choice(first_names)} {random.choice(patronymics)}'
            position = random.choice(positions)
            
            # Случайная дата приема на работу за последние 10 лет
            start_date = datetime(2015, 1, 1)
            end_date = datetime(2025, 12, 1)
            time_between_dates = end_date - start_date
            days_between_dates = time_between_dates.days
            random_number_of_days = random.randrange(days_between_dates)
            hire_date = start_date + timedelta(days=random_number_of_days)
            
            # Случайная зарплата от 30000 до 300000
            salary = round(random.uniform(30000, 300000), 2)
            
            # Случайное подразделение (выбираем только из конечных подразделений, не из главного)
            # Исключаем главное подразделение (уровень 0) и выбираем только из подразделений уровней 1-5
            all_departments = [dept for level in departments[1:] for dept in level]
            department = random.choice(all_departments)
            
            # Создаем сотрудника
            Employee.objects.create(
                full_name=full_name,
                position=position,
                hire_date=hire_date.date(),
                salary=salary,
                department=department
            )
            
            created_employees += 1
            
            # Выводим прогресс каждые 10000 сотрудников
            if created_employees % 10000 == 0:
                self.stdout.write(f'Created {created_employees} employees...')

        # Выводим итоговую статистику
        total_departments = Department.objects.count()
        total_employees = Employee.objects.count()
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nGeneration completed successfully!\n'
                f'Created {total_employees} employees in {total_departments} departments\n'
                f'(1 main department and {total_departments - 1} subordinate departments in {num_levels} levels)'
            )
        )
