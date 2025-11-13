from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.db import transaction
from .models import User, StudentProfile, TeacherProfile, ParentProfile

class UserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'role', 'first_name', 'last_name')

class UserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')

class StudentSignUpForm(UserCreationForm):
    student_id = forms.CharField(max_length=20)
    grade_level = forms.CharField(max_length=20)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    @transaction.atomic
    def save(self):
        user = super().save(commit=False)
        user.role = User.Role.STUDENT
        user.save()
        StudentProfile.objects.create(
            user=user,
            student_id=self.cleaned_data.get('student_id'),
            grade_level=self.cleaned_data.get('grade_level')
        )
        return user

class TeacherSignUpForm(UserCreationForm):
    employee_id = forms.CharField(max_length=20)
    qualifications = forms.CharField(widget=forms.Textarea)
    subjects = forms.CharField(help_text='Enter subjects separated by commas')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    @transaction.atomic
    def save(self):
        user = super().save(commit=False)
        user.role = User.Role.TEACHER
        user.save()
        TeacherProfile.objects.create(
            user=user,
            employee_id=self.cleaned_data.get('employee_id'),
            qualifications=self.cleaned_data.get('qualifications'),
            subjects=self.cleaned_data.get('subjects').split(',')
        )
        return user

class ParentSignUpForm(UserCreationForm):
    occupation = forms.CharField(max_length=100, required=False)
    emergency_contact = forms.CharField(max_length=15, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    @transaction.atomic
    def save(self):
        user = super().save(commit=False)
        user.role = User.Role.PARENT
        user.save()
        ParentProfile.objects.create(
            user=user,
            occupation=self.cleaned_data.get('occupation'),
            emergency_contact=self.cleaned_data.get('emergency_contact')
        )
        return user

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'bio', 'date_of_birth', 'profile_picture', 'phone_number')