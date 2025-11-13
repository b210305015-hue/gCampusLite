from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.forms import modelformset_factory
from django.db.models import Avg
from django.http import HttpResponseForbidden
from .models import Assessment, Grade, CourseGrade, GradingScale
from .forms import (AssessmentForm, GradeForm, GradeFormSet, 
                   CourseGradeForm, GradingScaleForm, GradingScaleFormSet)
from coursework.models import Course
from accounts.models import User

@login_required
def teacher_grading_dashboard(request):
    if request.user.role != 'TEACHER':
        messages.error(request, "Access denied. Only teachers can view this page.")
        return redirect('accounts:dashboard')
    
    # Get all courses taught by the teacher
    courses = Course.objects.filter(teacher=request.user)
    
    # Get assessment counts and average grades for each course
    courses_data = []
    for course in courses:
        assessments = Assessment.objects.filter(course=course)
        total_students = course.students.count()
        course_data = {
            'course': course,
            'assessment_count': assessments.count(),
            'total_students': total_students,
            'needs_grading': sum(1 for a in assessments if Grade.objects.filter(assessment=a).count() < total_students),
        }
        courses_data.append(course_data)

    context = {
        'courses_data': courses_data,
    }
    return render(request, 'assessment/teacher_grading_dashboard.html', context)

@login_required
def assessment_list(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if not request.user.is_teacher and not request.user.is_superuser:
        return HttpResponseForbidden("Access denied")
    
    assessments = Assessment.objects.filter(course=course)
    context = {
        'course': course,
        'assessments': assessments
    }
    return render(request, 'assessment/assessment_list.html', context)

@login_required
def assessment_create(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if not request.user.is_teacher and not request.user.is_superuser:
        return HttpResponseForbidden("Access denied")

    if request.method == 'POST':
        form = AssessmentForm(request.POST)
        if form.is_valid():
            assessment = form.save(commit=False)
            assessment.course = course
            assessment.created_by = request.user
            assessment.save()
            messages.success(request, 'Assessment created successfully.')
            return redirect('assessment_list', course_id=course.id)
    else:
        form = AssessmentForm()

    return render(request, 'assessment/assessment_form.html', {'form': form, 'course': course})

@login_required
def assessment_edit(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id)
    if not request.user.is_teacher and not request.user.is_superuser:
        return HttpResponseForbidden("Access denied")

    if request.method == 'POST':
        form = AssessmentForm(request.POST, instance=assessment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Assessment updated successfully.')
            return redirect('assessment_list', course_id=assessment.course.id)
    else:
        form = AssessmentForm(instance=assessment)

    return render(request, 'assessment/assessment_form.html', {
        'form': form,
        'course': assessment.course,
        'assessment': assessment
    })

@login_required
def grade_students(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id)
    if not request.user.is_teacher and not request.user.is_superuser:
        return HttpResponseForbidden("Access denied")

    GradeFormSet = modelformset_factory(Grade, form=GradeForm, extra=0)
    students = assessment.course.enrolled_students.all()
    
    # Create grade instances for students who don't have them yet
    for student in students:
        Grade.objects.get_or_create(
            assessment=assessment,
            student=student,
            defaults={'marks_obtained': 0}
        )

    queryset = Grade.objects.filter(assessment=assessment)
    
    if request.method == 'POST':
        formset = GradeFormSet(request.POST, queryset=queryset)
        if formset.is_valid():
            instances = formset.save(commit=False)
            for instance in instances:
                instance.assessment = assessment
                instance.save()
            messages.success(request, 'Grades saved successfully.')
            return redirect('assessment_list', course_id=assessment.course.id)
    else:
        formset = GradeFormSet(queryset=queryset)

    return render(request, 'assessment/grade_students.html', {
        'formset': formset,
        'assessment': assessment,
        'course': assessment.course
    })

@login_required
def student_grades(request):
    if request.user.role != 'STUDENT':
        messages.error(request, "Access denied. Only students can view this page.")
        return redirect('accounts:dashboard')
    
    # Get all courses the student is enrolled in
    courses = Course.objects.filter(students=request.user)
    
    # Get grades for each course
    courses_data = []
    for course in courses:
        grades = Grade.objects.filter(
            student=request.user,
            assessment__course=course
        )
        course_grade = CourseGrade.objects.filter(
            student=request.user,
            course=course
        ).first()
        
        course_data = {
            'course': course,
            'grades': grades,
            'course_grade': course_grade,
            'average': grades.aggregate(Avg('marks_obtained'))['marks_obtained__avg']
        }
        courses_data.append(course_data)

    context = {
        'courses_data': courses_data,
    }
    return render(request, 'assessment/student_grades.html', context)

@login_required
def course_grades(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if not request.user.is_student and not request.user.is_teacher and not request.user.is_superuser:
        return HttpResponseForbidden("Access denied")

    if request.user.role == 'STUDENT':
        grades = Grade.objects.filter(
            student=request.user,
            assessment__course=course
        )
        course_grade = CourseGrade.objects.filter(
            student=request.user,
            course=course
        ).first()
    else:
        grades = Grade.objects.filter(assessment__course=course)
        course_grade = None

    context = {
        'course': course,
        'grades': grades,
        'course_grade': course_grade
    }
    return render(request, 'assessment/course_grades.html', context)

@login_required
def grading_scale_manage(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Access denied")

    GradingScaleFormSet = modelformset_factory(
        GradingScale,
        form=GradingScaleForm,
        extra=1,
        can_delete=True
    )

    if request.method == 'POST':
        formset = GradingScaleFormSet(request.POST)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Grading scale updated successfully.')
            return redirect('grading_scale_manage')
    else:
        formset = GradingScaleFormSet()

    return render(request, 'assessment/grading_scale_form.html', {'formset': formset})

@login_required
def calculate_course_grades(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if not request.user.is_teacher and not request.user.is_superuser:
        return HttpResponseForbidden("Access denied")

    students = course.enrolled_students.all()
    for student in students:
        grades = Grade.objects.filter(
            student=student,
            assessment__course=course
        )
        
        total_weighted_score = 0
        total_weight = 0
        
        for grade in grades:
            weight = grade.assessment.weight_percentage
            score = (grade.marks_obtained / grade.assessment.total_marks) * 100
            total_weighted_score += score * weight
            total_weight += weight
        
        if total_weight > 0:
            final_percentage = total_weighted_score / total_weight
            
            # Find the appropriate grade from the grading scale
            grade_scale = GradingScale.objects.filter(
                min_percentage__lte=final_percentage,
                max_percentage__gte=final_percentage
            ).first()
            
            if grade_scale:
                CourseGrade.objects.update_or_create(
                    course=course,
                    student=student,
                    defaults={
                        'final_grade': grade_scale.grade,
                        'gpa_points': grade_scale.gpa_points
                    }
                )

    messages.success(request, 'Course grades calculated successfully.')
    return redirect('student_grades', course_id=course.id)
