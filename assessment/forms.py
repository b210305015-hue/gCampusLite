from django import forms
from .models import Assessment, Grade, CourseGrade, GradingScale

class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ['title', 'description', 'assessment_type', 'date', 'duration',
                 'total_marks', 'passing_marks', 'weight_percentage', 'instructions']
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'duration': forms.TextInput(attrs={'placeholder': 'HH:MM:SS'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'instructions': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_weight_percentage(self):
        weight = self.cleaned_data['weight_percentage']
        if weight <= 0 or weight > 100:
            raise forms.ValidationError("Weight percentage must be between 0 and 100.")
        return weight

class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['marks_obtained', 'feedback']
        widgets = {
            'feedback': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_marks_obtained(self):
        marks = self.cleaned_data['marks_obtained']
        if marks < 0 or marks > self.instance.assessment.total_marks:
            raise forms.ValidationError(f"Marks must be between 0 and {self.instance.assessment.total_marks}.")
        return marks

class GradeFormSet(forms.BaseModelFormSet):
    def __init__(self, *args, assessment=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.assessment = assessment
        if assessment:
            for form in self.forms:
                form.instance.assessment = assessment

    def clean(self):
        super().clean()
        for form in self.forms:
            if form.cleaned_data and form.cleaned_data.get('marks_obtained'):
                if form.cleaned_data['marks_obtained'] > self.assessment.total_marks:
                    raise forms.ValidationError(
                        f"Marks cannot exceed the total marks ({self.assessment.total_marks}).")

class CourseGradeForm(forms.ModelForm):
    class Meta:
        model = CourseGrade
        fields = ['final_grade', 'remarks']
        widgets = {
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }

class GradingScaleForm(forms.ModelForm):
    class Meta:
        model = GradingScale
        fields = ['grade', 'min_percentage', 'max_percentage', 'gpa_points', 'description']

    def clean(self):
        cleaned_data = super().clean()
        min_pct = cleaned_data.get('min_percentage')
        max_pct = cleaned_data.get('max_percentage')
        
        if min_pct and max_pct and min_pct >= max_pct:
            raise forms.ValidationError("Minimum percentage must be less than maximum percentage.")
        
        if min_pct < 0 or (max_pct and max_pct > 100):
            raise forms.ValidationError("Percentages must be between 0 and 100.")
        
        return cleaned_data

class GradingScaleFormSet(forms.BaseModelFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        grades = []
        min_percentages = []
        max_percentages = []

        for form in self.forms:
            if form.cleaned_data:
                grade = form.cleaned_data['grade']
                min_pct = form.cleaned_data['min_percentage']
                max_pct = form.cleaned_data['max_percentage']

                if grade in grades:
                    raise forms.ValidationError("Grade letters must be unique.")
                grades.append(grade)

                if min_pct in min_percentages or max_pct in max_percentages:
                    raise forms.ValidationError("Percentage ranges must not overlap.")
                min_percentages.append(min_pct)
                max_percentages.append(max_pct)