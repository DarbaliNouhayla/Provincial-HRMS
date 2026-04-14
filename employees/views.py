from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q, Count
from django.http import HttpResponse
from django.utils.decorators import method_decorator
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import io
from datetime import datetime, date

from .models import Employee, Department, MedicalCertificate, ExceptionalLeave, AnnualLeave
from .forms import (EmployeeForm, DepartmentForm, MedicalCertificateForm, 
                   ExceptionalLeaveForm, AnnualLeaveForm, EmployeeSearchForm)


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

# Create your views here.
class AdminManagerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return (hasattr(self.request.user, 'employee') and 
                self.request.user.employee.role in ['ADMIN', 'MANAGER'])

@login_required
def dashboard(request):
    context = {
        'total_employees': Employee.objects.count(),
        'total_departments': Department.objects.count(),
        'active_medical_certificates': MedicalCertificate.objects.filter(
            start_date__lte=date.today(),
            end_date__gte=date.today()
        ).count(),
        'pending_exceptional_leaves': ExceptionalLeave.objects.filter(status='PENDING').count(),
        'pending_annual_leaves': AnnualLeave.objects.filter(status='PENDING').count(),
        'recent_employees': Employee.objects.order_by('-created_at')[:5],
    }
    return render(request, 'employees/dashboard.html', context)



class ProfileView(APIView):
    permission_classes = [IsAuthenticated]  # Only authenticated users can access

    def get(self, request):
        user = request.user
        return Response({
            "id": user.id,
            "username": user.username,
            "email": user.email
        })
    

    
class EmployeeListView(LoginRequiredMixin, ListView):
    model = Employee
    template_name = 'employees/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 20

    def get_queryset(self):
        queryset = Employee.objects.select_related('user', 'department')
        form = EmployeeSearchForm(self.request.GET)
        
        if form.is_valid():
            search = form.cleaned_data.get('search')
            department = form.cleaned_data.get('department')
            
            if search:
                queryset = queryset.filter(
                    Q(user__first_name__icontains=search) |
                    Q(user__last_name__icontains=search) |
                    Q(ppr__icontains=search)
                )
            
            if department:
                queryset = queryset.filter(department=department)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = EmployeeSearchForm(self.request.GET)
        return context

class EmployeeCreateView(LoginRequiredMixin, AdminManagerRequiredMixin, CreateView):
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employee_list')

    def form_valid(self, form):
        messages.success(self.request, 'Employee created successfully.')
        return super().form_valid(form)

class EmployeeUpdateView(LoginRequiredMixin, AdminManagerRequiredMixin, UpdateView):
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employee_list')

    def form_valid(self, form):
        messages.success(self.request, 'Employee updated successfully.')
        return super().form_valid(form)

class EmployeeDeleteView(LoginRequiredMixin, AdminManagerRequiredMixin, DeleteView):
    model = Employee
    template_name = 'employees/employee_confirm_delete.html'
    success_url = reverse_lazy('employee_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Employee deleted successfully.')
        return super().delete(request, *args, **kwargs)

class DepartmentListView(LoginRequiredMixin, ListView):
    model = Department
    template_name = 'employees/department_list.html'
    context_object_name = 'departments'

    def get_queryset(self):
        return Department.objects.annotate(employee_count=Count('employees'))

class DepartmentCreateView(LoginRequiredMixin, AdminManagerRequiredMixin, CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'employees/department_form.html'
    success_url = reverse_lazy('department_list')

class DepartmentUpdateView(LoginRequiredMixin, AdminManagerRequiredMixin, UpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'employees/department_form.html'
    success_url = reverse_lazy('department_list')

class DepartmentDeleteView(LoginRequiredMixin, AdminManagerRequiredMixin, DeleteView):
    model = Department
    template_name = 'employees/department_confirm_delete.html'
    success_url = reverse_lazy('department_list')

class MedicalCertificateListView(LoginRequiredMixin, ListView):
    model = MedicalCertificate
    template_name = 'employees/medical_certificate_list.html'
    context_object_name = 'certificates'
    paginate_by = 20

    def get_queryset(self):
        queryset = MedicalCertificate.objects.select_related('employee__user')
        if hasattr(self.request.user, 'employee') and self.request.user.employee.role == 'EMPLOYEE':
            queryset = queryset.filter(employee=self.request.user.employee)
        return queryset

class MedicalCertificateCreateView(LoginRequiredMixin, CreateView):
    model = MedicalCertificate
    form_class = MedicalCertificateForm
    template_name = 'employees/medical_certificate_form.html'
    success_url = reverse_lazy('medical_certificate_list')

    def form_valid(self, form):
        certificate = form.save(commit=False)
        certificate.employee = self.request.user.employee  
        certificate.save()
        messages.success(self.request, 'Medical certificate submitted successfully.')
        return redirect(self.success_url)

class ExceptionalLeaveListView(LoginRequiredMixin, ListView):
    model = ExceptionalLeave
    template_name = 'employees/leave_list.html'
    context_object_name = 'leaves'
    paginate_by = 20

    def get_queryset(self):
        queryset = ExceptionalLeave.objects.select_related('employee__user')
        if hasattr(self.request.user, 'employee') and self.request.user.employee.role == 'EMPLOYEE':
            queryset = queryset.filter(employee=self.request.user.employee)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['leave_type'] = 'Exceptional'
        context['create_url'] = 'exceptional_leave_create'
        return context

class AnnualLeaveListView(LoginRequiredMixin, ListView):
    model = AnnualLeave
    template_name = 'employees/leave_list.html'
    context_object_name = 'leaves'
    paginate_by = 20

    def get_queryset(self):
        queryset = AnnualLeave.objects.select_related('employee__user')
        if hasattr(self.request.user, 'employee') and self.request.user.employee.role == 'EMPLOYEE':
            queryset = queryset.filter(employee=self.request.user.employee)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['leave_type'] = 'Annual'
        context['create_url'] = 'annual_leave_create'
        return context

class ExceptionalLeaveCreateView(LoginRequiredMixin, CreateView):
    model = ExceptionalLeave
    form_class = ExceptionalLeaveForm
    template_name = 'employees/leave_form.html'
    success_url = reverse_lazy('exceptional_leave_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['leave_type'] = 'Exceptional'
        if hasattr(self.request.user, 'employee'):
            context['remaining_days'] = self.request.user.employee.exceptional_days_remaining()
        return context

class AnnualLeaveCreateView(LoginRequiredMixin, CreateView):
    model = AnnualLeave
    form_class = AnnualLeaveForm
    template_name = 'employees/leave_form.html'
    success_url = reverse_lazy('annual_leave_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['leave_type'] = 'Annual'
        if hasattr(self.request.user, 'employee'):
            context['remaining_days'] = self.request.user.employee.annual_days_remaining()
        return context

@login_required
def approve_exceptional_leave(request, pk):
    if not (hasattr(request.user, 'employee') and request.user.employee.role in ['ADMIN', 'MANAGER']):
        messages.error(request, 'Permission denied.')
        return redirect('exceptional_leave_list')
    
    leave = get_object_or_404(ExceptionalLeave, pk=pk)
    leave.status = 'APPROVED'
    leave.approved_by = request.user
    leave.save()
    messages.success(request, 'Leave approved successfully.')
    return redirect('exceptional_leave_list')

@login_required
def reject_exceptional_leave(request, pk):
    if not (hasattr(request.user, 'employee') and request.user.employee.role in ['ADMIN', 'MANAGER']):
        messages.error(request, 'Permission denied.')
        return redirect('exceptional_leave_list')
    
    leave = get_object_or_404(ExceptionalLeave, pk=pk)
    leave.status = 'REJECTED'
    leave.approved_by = request.user
    leave.save()
    messages.success(request, 'Leave rejected.')
    return redirect('exceptional_leave_list')

@login_required
def approve_annual_leave(request, pk):
    if not (hasattr(request.user, 'employee') and request.user.employee.role in ['ADMIN', 'MANAGER']):
        messages.error(request, 'Permission denied.')
        return redirect('annual_leave_list')
    
    leave = get_object_or_404(AnnualLeave, pk=pk)
    leave.status = 'APPROVED'
    leave.approved_by = request.user
    leave.save()
    messages.success(request, 'Leave approved successfully.')
    return redirect('annual_leave_list')

@login_required
def reject_annual_leave(request, pk):
    if not (hasattr(request.user, 'employee') and request.user.employee.role in ['ADMIN', 'MANAGER']):
        messages.error(request, 'Permission denied.')
        return redirect('annual_leave_list')
    
    leave = get_object_or_404(AnnualLeave, pk=pk)
    leave.status = 'REJECTED'
    leave.approved_by = request.user
    leave.save()
    messages.success(request, 'Leave rejected.')
    return redirect('annual_leave_list')

@login_required
def reports_view(request):
    return render(request, 'employees/reports.html')

@login_required
def export_employees_by_department_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="employees_by_department.pdf"'

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    elements.append(Paragraph("Employees by Department", title_style))
    elements.append(Spacer(1, 20))

    departments = Department.objects.prefetch_related('employees__user').all()
    
    for department in departments:
        # Department header
        dept_style = ParagraphStyle(
            'DeptHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.darkblue
        )
        elements.append(Paragraph(f"Department: {department.name}", dept_style))
        
        # Employee table
        data = [['PPR', 'Name', 'Recruitment Date']]
        for employee in department.employees.all():
            data.append([
                employee.ppr,
                employee.get_full_name(),
                employee.recruitment_date.strftime('%Y-%m-%d')
            ])
        
        if len(data) > 1:
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(table)
        else:
            elements.append(Paragraph("No employees in this department", styles['Normal']))
        
        elements.append(Spacer(1, 20))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response

@login_required
def export_leave_calendar_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="leave_calendar.pdf"'

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph("Approved Leave Calendar", title_style))
    elements.append(Spacer(1, 20))

    # Exceptional Leaves
    elements.append(Paragraph("Exceptional Leaves", styles['Heading2']))
    exc_leaves = ExceptionalLeave.objects.filter(status='APPROVED').select_related('employee__user')
    
    if exc_leaves.exists():
        data = [['Employee', 'Start Date', 'End Date', 'Duration', 'Reason']]
        for leave in exc_leaves:
            data.append([
                leave.employee.get_full_name(),
                leave.start_date.strftime('%Y-%m-%d'),
                leave.end_date.strftime('%Y-%m-%d'),
                f"{leave.duration_days()} days",
                leave.reason[:50] + "..." if len(leave.reason) > 50 else leave.reason
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("No approved exceptional leaves", styles['Normal']))

    elements.append(Spacer(1, 20))

    # Annual Leaves
    elements.append(Paragraph("Annual Leaves", styles['Heading2']))
    ann_leaves = AnnualLeave.objects.filter(status='APPROVED').select_related('employee__user')
    
    if ann_leaves.exists():
        data = [['Employee', 'Start Date', 'End Date', 'Duration', 'Reason']]
        for leave in ann_leaves:
            data.append([
                leave.employee.get_full_name(),
                leave.start_date.strftime('%Y-%m-%d'),
                leave.end_date.strftime('%Y-%m-%d'),
                f"{leave.duration_days()} days",
                leave.reason[:50] + "..." if len(leave.reason) > 50 else leave.reason
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("No approved annual leaves", styles['Normal']))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response

@login_required
def export_active_medical_certificates_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="active_medical_certificates.pdf"'

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph("Active Medical Certificates", title_style))
    elements.append(Spacer(1, 20))

    today = date.today()
    certificates = MedicalCertificate.objects.filter(
        start_date__lte=today,
        end_date__gte=today
    ).select_related('employee__user')

    if certificates.exists():
        data = [['Employee', 'PPR', 'Start Date', 'End Date', 'Duration', 'Reason']]
        for cert in certificates:
            data.append([
                cert.employee.get_full_name(),
                cert.employee.ppr,
                cert.start_date.strftime('%Y-%m-%d'),
                cert.end_date.strftime('%Y-%m-%d'),
                f"{cert.duration_days()} days",
                cert.reason[:40] + "..." if len(cert.reason) > 40 else cert.reason
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("No active medical certificates", styles['Normal']))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response

@login_required
def export_departments_report_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="departments_report.pdf"'

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph("Departments Report", title_style))
    elements.append(Spacer(1, 20))

    departments = Department.objects.annotate(employee_count=Count('employees')).all()
    
    if departments.exists():
        data = [['Department Name', 'Description', 'Employee Count', 'Created Date']]
        for dept in departments:
            data.append([
                dept.name,
                dept.description[:50] + "..." if len(dept.description) > 50 else dept.description,
                str(dept.employee_count),
                dept.created_at.strftime('%Y-%m-%d')
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        
        # Add summary
        elements.append(Spacer(1, 30))
        elements.append(Paragraph("Summary", styles['Heading2']))
        elements.append(Paragraph(f"Total Departments: {departments.count()}", styles['Normal']))
        elements.append(Paragraph(f"Total Employees across all departments: {sum(dept.employee_count for dept in departments)}", styles['Normal']))
    else:
        elements.append(Paragraph("No departments found", styles['Normal']))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response

@login_required
def export_employees_report_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="employees_report.pdf"'

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph("Complete Employee Report", title_style))
    elements.append(Spacer(1, 20))

    employees = Employee.objects.select_related('user', 'department').all()
    
    if employees.exists():
        data = [['Name', 'PPR', 'Email', 'Department', 'Role', 'Recruitment Date']]
        for employee in employees:
            data.append([
                employee.get_full_name(),
                employee.ppr,
                employee.user.email,
                employee.department.name,
                employee.get_role_display(),
                employee.recruitment_date.strftime('%Y-%m-%d')
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        
        # Add statistics
        elements.append(Spacer(1, 30))
        elements.append(Paragraph("Statistics", styles['Heading2']))
        
        role_stats = {}
        for employee in employees:
            role = employee.get_role_display()
            role_stats[role] = role_stats.get(role, 0) + 1
        
        for role, count in role_stats.items():
            elements.append(Paragraph(f"{role}s: {count}", styles['Normal']))
            
        elements.append(Paragraph(f"Total Employees: {employees.count()}", styles['Normal']))
    else:
        elements.append(Paragraph("No employees found", styles['Normal']))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response