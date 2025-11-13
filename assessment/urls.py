from django.urls import path
from . import views

app_name = 'assessment'

urlpatterns = [
    # Teacher views
    path('teacher/grades/', views.teacher_grading_dashboard, name='teacher_grades'),
    path('course/<int:course_id>/assessments/', views.assessment_list, name='assessment_list'),
    path('course/<int:course_id>/assessment/create/', views.assessment_create, name='assessment_create'),
    path('assessment/<int:assessment_id>/edit/', views.assessment_edit, name='assessment_edit'),
    path('assessment/<int:assessment_id>/grade/', views.grade_students, name='grade_students'),
    
    # Student views
    path('student/grades/', views.student_grades, name='student_grades'),
    path('course/<int:course_id>/grades/', views.course_grades, name='course_grades'),
    
    # Common views
    path('grading-scale/', views.grading_scale_manage, name='grading_scale_manage'),
    path('course/<int:course_id>/calculate-grades/', views.calculate_course_grades, name='calculate_course_grades'),
]