from django.db import models
from django.conf import settings
from coursework.models import Course

class Assessment(models.Model):
    class Type(models.TextChoices):
        QUIZ = 'QUIZ', 'Quiz'
        EXAM = 'EXAM', 'Exam'
        MIDTERM = 'MIDTERM', 'Midterm'
        FINAL = 'FINAL', 'Final'
        PROJECT = 'PROJECT', 'Project'

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assessments')
    title = models.CharField(max_length=200)
    description = models.TextField()
    assessment_type = models.CharField(max_length=7, choices=Type.choices)
    date = models.DateTimeField()
    duration = models.DurationField()
    total_marks = models.DecimalField(max_digits=5, decimal_places=2)
    passing_marks = models.DecimalField(max_digits=5, decimal_places=2)
    weight_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    instructions = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course.code} - {self.title}"

class Grade(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='grades')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='grades')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    feedback = models.TextField(blank=True)
    graded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='grades_given')
    graded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['assessment', 'student']

    def __str__(self):
        return f"{self.student.username} - {self.assessment.title} - {self.marks_obtained}"

class CourseGrade(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='course_grades')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_grades')
    final_grade = models.CharField(max_length=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    remarks = models.TextField(blank=True)
    calculated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['course', 'student']

    def __str__(self):
        return f"{self.student.username} - {self.course.code} - {self.final_grade}"

class GradingScale(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='grading_scales')
    grade = models.CharField(max_length=2)
    min_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    max_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    gpa_points = models.DecimalField(max_digits=3, decimal_places=2)
    description = models.CharField(max_length=50, blank=True)

    class Meta:
        unique_together = ['course', 'grade']
        ordering = ['-min_percentage']

    def __str__(self):
        return f"{self.course.code} - {self.grade} ({self.min_percentage}% - {self.max_percentage}%)"
