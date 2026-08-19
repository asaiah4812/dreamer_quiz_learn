from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, StudentProfile

class StudentRegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': 'JohnDoe'
    }))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': 'student@university.edu'
    }))
    institution = forms.CharField(max_length=255, required=False, widget=forms.TextInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': 'Harvard University'
    }))
    field_of_study = forms.CharField(max_length=255, required=False, widget=forms.TextInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': 'Computer Science'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': '••••••••'
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': '••••••••'
    }))

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email address already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
            profile = user.profile
            profile.institution = self.cleaned_data.get('institution', '')
            profile.field_of_study = self.cleaned_data.get('field_of_study', '')
            profile.save()
        return user


class StudentLoginForm(AuthenticationForm):
    username = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': 'student@university.edu'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'w-full px-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 text-sm',
        'placeholder': '••••••••'
    }))


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['institution', 'field_of_study', 'bio', 'avatar']
        widgets = {
            'institution': forms.TextInput(attrs={'class': 'w-full px-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white text-sm'}),
            'field_of_study': forms.TextInput(attrs={'class': 'w-full px-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white text-sm'}),
            'bio': forms.Textarea(attrs={'class': 'w-full px-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white text-sm', 'rows': 4}),
        }
