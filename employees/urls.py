from django.urls import path
from . import views

from .views import ProfileView




urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('profile/', ProfileView.as_view(), name='profile'),
    
    # Employee URLs
    path('employees/', views.EmployeeListView.as_view(), name='employee_list'),
    path('employees/create/', views.EmployeeCreateView.as_view(), name='employee_create'),
    path('employees/<int:pk>/edit/', views.EmployeeUpdateView.as_view(), name='employee_edit'),
    path('employees/<int:pk>/delete/', views.EmployeeDeleteView.as_view(), name='employee_delete'),
    
    # Department URLs
    path('departments/', views.DepartmentListView.as_view(), name='department_list'),
    path('departments/create/', views.DepartmentCreateView.as_view(), name='department_create'),
    path('departments/<int:pk>/edit/', views.DepartmentUpdateView.as_view(), name='department_edit'),
    path('departments/<int:pk>/delete/', views.DepartmentDeleteView.as_view(), name='department_delete'),
    
    # Medical Certificate URLs
    path('medical-certificates/', views.MedicalCertificateListView.as_view(), name='medical_certificate_list'),
    path('medical-certificates/create/', views.MedicalCertificateCreateView.as_view(), name='medical_certificate_create'),
    
    # Leave URLs
    path('exceptional-leaves/', views.ExceptionalLeaveListView.as_view(), name='exceptional_leave_list'),
    path('exceptional-leaves/create/', views.ExceptionalLeaveCreateView.as_view(), name='exceptional_leave_create'),
    path('exceptional-leaves/<int:pk>/approve/', views.approve_exceptional_leave, name='approve_exceptional_leave'),
    path('exceptional-leaves/<int:pk>/reject/', views.reject_exceptional_leave, name='reject_exceptional_leave'),
    
    path('annual-leaves/', views.AnnualLeaveListView.as_view(), name='annual_leave_list'),
    path('annual-leaves/create/', views.AnnualLeaveCreateView.as_view(), name='annual_leave_create'),
    path('annual-leaves/<int:pk>/approve/', views.approve_annual_leave, name='approve_annual_leave'),
    path('annual-leaves/<int:pk>/reject/', views.reject_annual_leave, name='reject_annual_leave'),
    
    # Reports
    path('reports/', views.reports_view, name='reports'),
    path('reports/employees-by-department/', views.export_employees_by_department_pdf, name='export_employees_by_department'),
    path('reports/leave-calendar/', views.export_leave_calendar_pdf, name='export_leave_calendar'),
    path('reports/active-medical-certificates/', views.export_active_medical_certificates_pdf, name='export_active_medical_certificates'),

    # Additional Reports
    path('reports/departments/', views.export_departments_report_pdf, name='export_departments_report'),
    path('reports/employees/', views.export_employees_report_pdf, name='export_employees_report'),

]
