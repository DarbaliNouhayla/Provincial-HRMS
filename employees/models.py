from django.db import models

from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from datetime import datetime, date

# Create your models here.
class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']

class Employee(models.Model):
    ROLE_CHOICES = [
        ('ADMIN', 'Administrator'),
        ('MANAGER', 'Manager'),
        ('EMPLOYEE', 'Employee'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    ppr = models.CharField(
        max_length=10, 
        unique=True, 
        
    )
    date_of_birth = models.DateField()
    recruitment_date = models.DateField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='employees')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='EMPLOYEE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} - {self.ppr}"

    def get_full_name(self):
        return f"{self.user.first_name} {self.user.last_name}"

    def get_exceptional_leaves_this_year(self):
        current_year = datetime.now().year
        return ExceptionalLeave.objects.filter(
            employee=self,
            start_date__year=current_year,
            status='APPROVED'
        )

    def get_annual_leaves_this_year(self):
        current_year = datetime.now().year
        return AnnualLeave.objects.filter(
            employee=self,
            start_date__year=current_year,
            status='APPROVED'
        )

    def exceptional_days_used_this_year(self):
        leaves = self.get_exceptional_leaves_this_year()
        return sum((leave.end_date - leave.start_date).days + 1 for leave in leaves)

    def annual_days_used_this_year(self):
        leaves = self.get_annual_leaves_this_year()
        return sum((leave.end_date - leave.start_date).days + 1 for leave in leaves)

    def exceptional_days_remaining(self):
        return max(0, 10 - self.exceptional_days_used_this_year())

    def annual_days_remaining(self):
        return max(0, 22 - self.annual_days_used_this_year())

    class Meta:
        ordering = ['user__last_name', 'user__first_name']

class MedicalCertificate(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='medical_certificates')
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    certificate_file = models.FileField(upload_to='medical_certificates/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.start_date and self.end_date:
            if self.start_date > self.end_date:
                raise ValidationError('Start date must be before end date.')

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.start_date} to {self.end_date}"

    @property
    def is_active(self):
        today = date.today()
        return self.start_date <= today <= self.end_date

    def duration_days(self):
        return (self.end_date - self.start_date).days + 1

    class Meta:
        ordering = ['-start_date']

class Leave(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    approved_by = models.ForeignKey(
            User,
            on_delete=models.SET_NULL,
            null=True, blank=True,
            related_name="%(class)s_approved_leaves"  # <— magic placeholder
        )    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.start_date and self.end_date:
            if self.start_date > self.end_date:
                raise ValidationError('Start date must be before end date.')

    def duration_days(self):
        return (self.end_date - self.start_date).days + 1

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.start_date} to {self.end_date}"

    class Meta:
        abstract = True
        ordering = ['-start_date']

class ExceptionalLeave(Leave):
    def clean(self):
        super().clean()
        if self.start_date and self.end_date:
            duration = self.duration_days()
            current_year = self.start_date.year
            
            # Get existing approved exceptional leaves for this year
            existing_leaves = ExceptionalLeave.objects.filter(
                employee=self.employee,
                start_date__year=current_year,
                status='APPROVED'
            ).exclude(pk=self.pk)
            
            used_days = sum((leave.end_date - leave.start_date).days + 1 for leave in existing_leaves)
            
            if used_days + duration > 10:
                remaining = 10 - used_days
                raise ValidationError(f'Exceptional leave exceeds limit. Only {remaining} days remaining for {current_year}.')

class AnnualLeave(Leave):
    def clean(self):
        super().clean()
        if self.start_date and self.end_date:
            duration = self.duration_days()
            current_year = self.start_date.year
            
            # Get existing approved annual leaves for this year
            existing_leaves = AnnualLeave.objects.filter(
                employee=self.employee,
                start_date__year=current_year,
                status='APPROVED'
            ).exclude(pk=self.pk)
            
            used_days = sum((leave.end_date - leave.start_date).days + 1 for leave in existing_leaves)
            
            if used_days + duration > 22:
                remaining = 22 - used_days
                raise ValidationError(f'Annual leave exceeds limit. Only {remaining} days remaining for {current_year}.')
