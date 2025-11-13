from django.urls import path
from . import views

app_name = 'records'

urlpatterns = [
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/course/<int:course_id>/', views.course_attendance, name='course_attendance'),
    path('attendance/take/<int:course_id>/', views.take_attendance, name='take_attendance'),
    path('attendance/edit/<int:record_id>/', views.edit_attendance, name='edit_attendance'),
    path('attendance/student/<int:student_id>/', views.student_attendance_records, name='attendance_records'),
    path('leave-requests/', views.leave_request_list, name='leave_request_list'),
    path('leave-requests/create/', views.create_leave_request, name='create_leave_request'),
    path('leave-requests/review/<int:request_id>/', views.review_leave_request, name='review_leave_request'),
]