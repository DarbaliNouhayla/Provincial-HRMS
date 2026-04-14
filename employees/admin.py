from django.contrib import admin

from .models import Department, Employee, MedicalCertificate, ExceptionalLeave, AnnualLeave



# Register your models here.
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'employee_count', 'created_at']
    search_fields = ['name']
    
    def employee_count(self, obj):
        return obj.employees.count()
    employee_count.short_description = 'Employee Count'

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'ppr', 'department', 'role', 'recruitment_date']
    list_filter = ['department', 'role', 'recruitment_date']
    search_fields = ['user__first_name', 'user__last_name', 'ppr']
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Full Name'

@admin.register(MedicalCertificate)
class MedicalCertificateAdmin(admin.ModelAdmin):
    list_display = ['employee', 'start_date', 'end_date', 'duration_days', 'is_active']
    list_filter = ['start_date', 'end_date']
    search_fields = ['employee__user__first_name', 'employee__user__last_name', 'employee__ppr']

@admin.register(ExceptionalLeave)
class ExceptionalLeaveAdmin(admin.ModelAdmin):
    list_display = ['employee', 'start_date', 'end_date', 'duration_days', 'status', 'approved_by']
    list_filter = ['status', 'start_date', 'end_date']
    search_fields = ['employee__user__first_name', 'employee__user__last_name']

@admin.register(AnnualLeave)
class AnnualLeaveAdmin(admin.ModelAdmin):
    list_display = ['employee', 'start_date', 'end_date', 'duration_days', 'status', 'approved_by']
    list_filter = ['status', 'start_date', 'end_date']
    search_fields = ['employee__user__first_name', 'employee__user__last_name']