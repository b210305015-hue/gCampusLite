from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import CreateView, UpdateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .models import User, StudentProfile, TeacherProfile, ParentProfile
from .forms import (
    StudentSignUpForm, TeacherSignUpForm, ParentSignUpForm,
    UserProfileForm
)

def register(request):
    return render(request, 'accounts/register.html')

class StudentSignUpView(CreateView):
    model = User
    form_class = StudentSignUpForm
    template_name = 'accounts/signup_form.html'

    def get_context_data(self, **kwargs):
        kwargs['user_type'] = 'student'
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, 'Welcome to GCampus! Your student account has been created.')
        return redirect('accounts:dashboard')

class TeacherSignUpView(CreateView):
    model = User
    form_class = TeacherSignUpForm
    template_name = 'accounts/signup_form.html'

    def get_context_data(self, **kwargs):
        kwargs['user_type'] = 'teacher'
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, 'Welcome to GCampus! Your teacher account has been created.')
        return redirect('accounts:dashboard')

class ParentSignUpView(CreateView):
    model = User
    form_class = ParentSignUpForm
    template_name = 'accounts/signup_form.html'

    def get_context_data(self, **kwargs):
        kwargs['user_type'] = 'parent'
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, 'Welcome to GCampus! Your parent account has been created.')
        return redirect('accounts:dashboard')

@login_required
def profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'accounts/profile.html', {'form': form})

class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'viewed_user'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        if user.role == User.Role.STUDENT:
            context['profile'] = user.student_profile
        elif user.role == User.Role.TEACHER:
            context['profile'] = user.teacher_profile
        elif user.role == User.Role.PARENT:
            context['profile'] = user.parent_profile
        return context

@login_required
def dashboard(request):
    user = request.user
    context = {
        'user': user,
    }

    if user.role == User.Role.STUDENT:
        context.update({
            'courses': user.courses_enrolled.all(),
            'assignments': [],  # Add logic to get assignments
            'grades': [],  # Add logic to get grades
            'attendance': [],  # Add logic to get attendance
        })
    elif user.role == User.Role.TEACHER:
        context.update({
            'courses': user.courses_teaching.all(),
            'students': [],  # Add logic to get students
            'pending_assignments': [],  # Add logic to get pending assignments
            'upcoming_classes': [],  # Add logic to get upcoming classes
        })
    elif user.role == User.Role.PARENT:
        children = user.children.all()
        context.update({
            'children': children,
            'children_courses': [],  # Add logic to get children's courses
            'children_grades': [],  # Add logic to get children's grades
            'children_attendance': [],  # Add logic to get children's attendance
        })

    return render(request, 'accounts/dashboard.html', context)
