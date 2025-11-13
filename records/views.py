from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.forms import modelformset_factory
from django.utils import timezone
from django.db import transaction
from django.core.paginator import Paginator
from .models import AttendanceRecord, AttendanceEntry, LeaveRequest
from .forms import AttendanceRecordForm, LeaveRequestForm
from coursework.models import Course

@login_required
def attendance_list(request):
    if request.user.role == 'TEACHER':
        courses = Course.objects.filter(teacher=request.user)
    elif request.user.role == 'STUDENT':
        courses = Course.objects.filter(students=request.user)
    else:
        courses = Course.objects.none()

    return render(request, 'records/attendance_list.html', {'courses': courses})

@login_required
def course_attendance(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    
    if request.user != course.teacher and request.user not in course.students.all():
        messages.error(request, "You don't have access to this course's attendance.")
        return redirect('records:attendance_list')

    records = AttendanceRecord.objects.filter(course=course)
    paginator = Paginator(records, 10)
    page = request.GET.get('page')
    records = paginator.get_page(page)

    if request.user == course.teacher:
        template = 'records/teacher_attendance.html'
    else:
        template = 'records/student_attendance.html'
        records = records.prefetch_related('entries').filter(entries__student=request.user)

    return render(request, template, {
        'course': course,
        'records': records,
    })

@login_required
def take_attendance(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.user != course.teacher:
        messages.error(request, "Only teachers can take attendance.")
        return redirect('records:course_attendance', course_id=course_id)

    students = course.students.all()
    AttendanceEntryFormSet = modelformset_factory(
        AttendanceEntry,
        fields=('status', 'remarks'),
        extra=len(students)
    )

    if request.method == 'POST':
        record_form = AttendanceRecordForm(request.POST)
        formset = AttendanceEntryFormSet(request.POST)

        if record_form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    record = record_form.save(commit=False)
                    record.course = course
                    record.created_by = request.user
                    record.save()

                    entries = formset.save(commit=False)
                    for entry, student in zip(entries, students):
                        entry.record = record
                        entry.student = student
                        entry.save()

                messages.success(request, 'Attendance recorded successfully.')
                return redirect('records:course_attendance', course_id=course_id)
            except Exception as e:
                messages.error(request, f'Error recording attendance: {str(e)}')
    else:
        record_form = AttendanceRecordForm()
        formset = AttendanceEntryFormSet(queryset=AttendanceEntry.objects.none())

    return render(request, 'records/take_attendance.html', {
        'course': course,
        'record_form': record_form,
        'formset': formset,
        'students': students,
    })

@login_required
def edit_attendance(request, record_id):
    record = get_object_or_404(AttendanceRecord, id=record_id)
    if request.user != record.course.teacher:
        messages.error(request, "Only teachers can edit attendance.")
        return redirect('records:course_attendance', course_id=record.course.id)

    AttendanceEntryFormSet = modelformset_factory(
        AttendanceEntry,
        fields=('status', 'remarks'),
        extra=0
    )

    if request.method == 'POST':
        record_form = AttendanceRecordForm(request.POST, instance=record)
        formset = AttendanceEntryFormSet(request.POST, queryset=record.entries.all())

        if record_form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    record_form.save()
                    formset.save()
                messages.success(request, 'Attendance updated successfully.')
                return redirect('records:course_attendance', course_id=record.course.id)
            except Exception as e:
                messages.error(request, f'Error updating attendance: {str(e)}')
    else:
        record_form = AttendanceRecordForm(instance=record)
        formset = AttendanceEntryFormSet(queryset=record.entries.all())

    return render(request, 'records/edit_attendance.html', {
        'record': record,
        'record_form': record_form,
        'formset': formset,
    })

@login_required
def leave_request_list(request):
    if request.user.role == 'STUDENT':
        leave_requests = LeaveRequest.objects.filter(student=request.user)
    elif request.user.role == 'TEACHER':
        courses = Course.objects.filter(teacher=request.user)
        students = [student for course in courses for student in course.students.all()]
        leave_requests = LeaveRequest.objects.filter(student__in=students)
    else:
        leave_requests = LeaveRequest.objects.none()

    paginator = Paginator(leave_requests, 10)
    page = request.GET.get('page')
    leave_requests = paginator.get_page(page)

    return render(request, 'records/leave_request_list.html', {'leave_requests': leave_requests})

@login_required
def create_leave_request(request):
    if request.user.role != 'STUDENT':
        messages.error(request, "Only students can submit leave requests.")
        return redirect('records:leave_request_list')

    if request.method == 'POST':
        form = LeaveRequestForm(request.POST, request.FILES)
        if form.is_valid():
            leave_request = form.save(commit=False)
            leave_request.student = request.user
            leave_request.save()
            messages.success(request, 'Leave request submitted successfully.')
            return redirect('records:leave_request_list')
    else:
        form = LeaveRequestForm()

    return render(request, 'records/leave_request_form.html', {'form': form})

@login_required
@login_required
def student_attendance_records(request, student_id):
    if request.user.id != student_id and request.user.role != 'TEACHER':
        messages.error(request, "You can only view your own attendance records.")
        return redirect('records:attendance_list')

    entries = AttendanceEntry.objects.filter(student_id=student_id)
    if request.user.role == 'STUDENT':
        # Only show entries from courses the student is enrolled in
        entries = entries.filter(record__course__students=request.user)
    elif request.user.role == 'TEACHER':
        # Only show entries from courses taught by the teacher
        entries = entries.filter(record__course__teacher=request.user)

    # Group entries by course
    courses = {}
    for entry in entries:
        course = entry.record.course
        if course not in courses:
            courses[course] = []
        courses[course].append(entry)

    return render(request, 'records/student_attendance_records.html', {
        'courses': courses,
        'student_id': student_id
    })

def review_leave_request(request, request_id):
    leave_request = get_object_or_404(LeaveRequest, id=request_id)
    if request.user.role != 'TEACHER':
        messages.error(request, "Only teachers can review leave requests.")
        return redirect('records:leave_request_list')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action in ['approve', 'reject']:
            leave_request.status = LeaveRequest.Status.APPROVED if action == 'approve' else LeaveRequest.Status.REJECTED
            leave_request.reviewed_by = request.user
            leave_request.review_date = timezone.now()
            leave_request.review_comments = request.POST.get('comments', '')
            leave_request.save()
            messages.success(request, f'Leave request {leave_request.status.lower()}.')
        return redirect('records:leave_request_list')

    return render(request, 'records/review_leave_request.html', {'leave_request': leave_request})
