from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Attendance
from coursework.models import Course

@login_required
def attendance_list(request):
    user = request.user
    context = {}
    
    if user.role == 'TEACHER':
        courses = user.courses_teaching.all()
        context['courses'] = courses
    elif user.role == 'STUDENT':
        attendance = Attendance.objects.filter(student=user)
        context['attendance_records'] = attendance
    
    return render(request, 'attendance/attendance_list.html', context)

@login_required
def mark_attendance(request, course_id):
    if request.user.role != 'TEACHER':
        messages.error(request, 'Only teachers can mark attendance.')
        return redirect('attendance:attendance_list')
        
    course = Course.objects.get(id=course_id)
    if request.method == 'POST':
        date = request.POST.get('date', timezone.now().date())
        students = request.POST.getlist('students')
        
        for student_id in students:
            Attendance.objects.create(
                course=course,
                student_id=student_id,
                date=date,
                status='PRESENT'
            )
        
        messages.success(request, 'Attendance marked successfully.')
        return redirect('attendance:attendance_list')
        
    context = {
        'course': course,
        'students': course.students.all(),
    }
    return render(request, 'attendance/mark_attendance.html', context)

@login_required
def attendance_report(request):
    user = request.user
    context = {}
    
    if user.role == 'TEACHER':
        courses = user.courses_teaching.all()
        context['courses'] = courses
    elif user.role == 'STUDENT':
        attendance = Attendance.objects.filter(student=user)
        context['attendance_records'] = attendance
        
    return render(request, 'attendance/attendance_report.html', context)

@login_required
def student_attendance(request, student_id):
    if not request.user.role in ['TEACHER', 'ADMIN']:
        messages.error(request, 'You do not have permission to view this page.')
        return redirect('attendance:attendance_list')
        
    attendance = Attendance.objects.filter(student_id=student_id)
    context = {
        'attendance_records': attendance,
        'student': attendance.first().student if attendance.exists() else None,
    }
    return render(request, 'attendance/student_attendance.html', context)
