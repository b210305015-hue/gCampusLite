from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Course, Material, Assignment, Submission
from .forms import CourseForm, MaterialForm, AssignmentForm, SubmissionForm
from accounts.models import User

@login_required
def course_list(request):
    if request.user.role == 'TEACHER':
        courses = Course.objects.filter(teacher=request.user)
    elif request.user.role == 'STUDENT':
        courses = Course.objects.filter(students=request.user)
    else:
        courses = Course.objects.none()
    
    paginator = Paginator(courses, 10)
    page = request.GET.get('page')
    courses = paginator.get_page(page)
    
    return render(request, 'coursework/course_list.html', {'courses': courses})

@login_required
def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if request.user not in course.students.all() and request.user != course.teacher:
        messages.error(request, "You don't have access to this course.")
        return redirect('coursework:course_list')
    
    materials = Material.objects.filter(course=course)
    assignments = Assignment.objects.filter(course=course)
    
    if request.user.role == 'STUDENT':
        submissions = Submission.objects.filter(
            assignment__in=assignments,
            student=request.user
        )
    else:
        submissions = None
    
    context = {
        'course': course,
        'materials': materials,
        'assignments': assignments,
        'submissions': submissions
    }
    return render(request, 'coursework/course_detail.html', context)

@login_required
def create_course(request):
    if request.user.role != 'TEACHER':
        messages.error(request, "Only teachers can create courses.")
        return redirect('coursework:course_list')
    
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.save()
            messages.success(request, 'Course created successfully.')
            return redirect('coursework:course_detail', course_id=course.id)
    else:
        form = CourseForm()
    
    return render(request, 'coursework/course_form.html', {'form': form, 'title': 'Create Course'})

@login_required
def edit_course(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if request.user != course.teacher:
        messages.error(request, "You don't have permission to edit this course.")
        return redirect('coursework:course_list')
    
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully.')
            return redirect('coursework:course_detail', course_id=course.id)
    else:
        form = CourseForm(instance=course)
    
    return render(request, 'coursework/course_form.html', {'form': form, 'title': 'Edit Course'})

@login_required
def create_assignment(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if request.user != course.teacher:
        messages.error(request, "You don't have permission to create assignments.")
        return redirect('coursework:course_detail', slug=course.slug)
    
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.course = course
            assignment.save()
            messages.success(request, 'Assignment created successfully.')
            return redirect('coursework:course_detail', course_id=course.id)
    else:
        form = AssignmentForm()
    
    return render(request, 'coursework/assignment_form.html', {'form': form, 'title': 'Create Assignment'})

@login_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    if request.user not in assignment.course.students.all():
        messages.error(request, "You don't have permission to submit to this assignment.")
        return redirect('coursework:course_detail', course_id=assignment.course.id)
    
    submission = Submission.objects.filter(assignment=assignment, student=request.user).first()
    
    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES, instance=submission)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = request.user
            submission.save()
            messages.success(request, 'Assignment submitted successfully.')
            return redirect('coursework:course_detail', course_id=assignment.course.id)
    else:
        form = SubmissionForm(instance=submission)
    
    context = {
        'form': form,
        'assignment': assignment,
        'title': 'Submit Assignment'
    }
    return render(request, 'coursework/submission_form.html', context)

@login_required
def add_course_material(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if request.user != course.teacher:
        messages.error(request, "You don't have permission to add course materials.")
        return redirect('coursework:course_detail', slug=course.slug)
    
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.course = course
            material.save()
            messages.success(request, 'Course material added successfully.')
            return redirect('coursework:course_detail', course_id=course.id)
    else:
        form = MaterialForm()
    
    return render(request, 'coursework/material_form.html', {'form': form, 'title': 'Add Course Material'})
