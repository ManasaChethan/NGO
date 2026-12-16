from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm

from .models import VolunteerProfile


class VolunteerRegistrationForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    volunteer_type = forms.ChoiceField(
        choices=VolunteerProfile.VOLUNTEER_TYPES
    )

    college_name = forms.CharField(required=False)
    course = forms.CharField(required=False)
    year_sem = forms.CharField(required=False)
    company_name = forms.CharField(required=False)

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'email',
            'password',
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered. Please log in."
            )

        return email

    def clean(self):
        cleaned_data = super().clean()

        volunteer_type = cleaned_data.get('volunteer_type')

        if volunteer_type == 'student':
            if not cleaned_data.get('college_name'):
                self.add_error(
                    'college_name',
                    'College name is required.'
                )

            if not cleaned_data.get('course'):
                self.add_error(
                    'course',
                    'Course is required.'
                )

        elif volunteer_type == 'employee':
            if not cleaned_data.get('company_name'):
                self.add_error(
                    'company_name',
                    'Company name is required.'
                )

        return cleaned_data


class VolunteerLoginForm(AuthenticationForm):
    pass