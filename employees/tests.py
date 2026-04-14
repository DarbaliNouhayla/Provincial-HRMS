from django.test import TestCase

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from datetime import date, timedelta
from .models import Department, Employee, ExceptionalLeave, AnnualLeave



# Create your tests here.
class EmployeeLeaveTestCase(TestCase):
    def setUp(self):
        # Create department
        self.department = Department.objects.create(
            name='IT Department',
            description='Information Technology'
        )
        
        # Create user and employee
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            first_name='John',
            last_name='Doe'
        )
        
        self.employee = Employee.objects.create(
            user=self.user,
            ppr='1234567890',
            date_of_birth=date(1990, 1, 1),
            recruitment_date=date(2020, 1, 1),
            department=self.department,
            role='EMPLOYEE'
        )

    def test_exceptional_leave_limit_validation(self):
        """Test that exceptional leave cannot exceed 10 days per year"""
        current_year = date.today().year
        
        # Create first exceptional leave (8 days)
        leave1 = ExceptionalLeave.objects.create(
            employee=self.employee,
            start_date=date(current_year, 3, 1),
            end_date=date(current_year, 3, 8),
            reason='Personal emergency',
            status='APPROVED'
        )
        
        # Try to create second exceptional leave (5 days) - should fail
        leave2 = ExceptionalLeave(
            employee=self.employee,
            start_date=date(current_year, 6, 1),
            end_date=date(current_year, 6, 5),
            reason='Another emergency',
            status='PENDING'
        )
        
        with self.assertRaises(ValidationError):
            leave2.clean()

    def test_exceptional_leave_within_limit(self):
        """Test that exceptional leave within limit is allowed"""
        current_year = date.today().year
        
        # Create first exceptional leave (5 days)
        leave1 = ExceptionalLeave.objects.create(
            employee=self.employee,
            start_date=date(current_year, 3, 1),
            end_date=date(current_year, 3, 5),
            reason='Personal emergency',
            status='APPROVED'
        )
        
        # Create second exceptional leave (3 days) - should succeed
        leave2 = ExceptionalLeave(
            employee=self.employee,
            start_date=date(current_year, 6, 1),
            end_date=date(current_year, 6, 3),
            reason='Another emergency',
            status='PENDING'
        )
        
        # This should not raise an exception
        leave2.clean()
        leave2.save()

    def test_annual_leave_limit_validation(self):
        """Test that annual leave cannot exceed 22 days per year"""
        current_year = date.today().year
        
        # Create first annual leave (20 days)
        leave1 = AnnualLeave.objects.create(
            employee=self.employee,
            start_date=date(current_year, 7, 1),
            end_date=date(current_year, 7, 20),
            reason='Summer vacation',
            status='APPROVED'
        )
        
        # Try to create second annual leave (5 days) - should fail
        leave2 = AnnualLeave(
            employee=self.employee,
            start_date=date(current_year, 12, 1),
            end_date=date(current_year, 12, 5),
            reason='Winter vacation',
            status='PENDING'
        )
        
        with self.assertRaises(ValidationError):
            leave2.clean()

    def test_annual_leave_within_limit(self):
        """Test that annual leave within limit is allowed"""
        current_year = date.today().year
        
        # Create first annual leave (15 days)
        leave1 = AnnualLeave.objects.create(
            employee=self.employee,
            start_date=date(current_year, 7, 1),
            end_date=date(current_year, 7, 15),
            reason='Summer vacation',
            status='APPROVED'
        )
        
        # Create second annual leave (5 days) - should succeed
        leave2 = AnnualLeave(
            employee=self.employee,
            start_date=date(current_year, 12, 1),
            end_date=date(current_year, 12, 5),
            reason='Winter vacation',
            status='PENDING'
        )
        
        # This should not raise an exception
        leave2.clean()
        leave2.save()

    def test_employee_leave_balance_calculation(self):
        """Test employee leave balance calculations"""
        current_year = date.today().year
        
        # Create some approved leaves
        ExceptionalLeave.objects.create(
            employee=self.employee,
            start_date=date(current_year, 3, 1),
            end_date=date(current_year, 3, 3),
            reason='Emergency',
            status='APPROVED'
        )
        
        AnnualLeave.objects.create(
            employee=self.employee,
            start_date=date(current_year, 7, 1),
            end_date=date(current_year, 7, 10),
            reason='Vacation',
            status='APPROVED'
        )
        
        # Test balance calculations
        self.assertEqual(self.employee.exceptional_days_used_this_year(), 3)
        self.assertEqual(self.employee.exceptional_days_remaining(), 7)
        self.assertEqual(self.employee.annual_days_used_this_year(), 10)
        self.assertEqual(self.employee.annual_days_remaining(), 12)

    def test_leave_date_validation(self):
        """Test that start date must be before end date"""
        leave = ExceptionalLeave(
            employee=self.employee,
            start_date=date(2024, 6, 10),
            end_date=date(2024, 6, 5),  # End before start
            reason='Invalid dates',
            status='PENDING'
        )
        
        with self.assertRaises(ValidationError):
            leave.clean()