from django import forms
from .models import AuthUserModel, TaskModel, Category


class RegisterForm(forms.ModelForm):
    password        = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}))

    class Meta:
        model  = AuthUserModel
        fields = ['full_name', 'username', 'email', 'password']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Full Name'}),
            'username':  forms.TextInput(attrs={'placeholder': 'Username'}),
            'email':     forms.EmailInput(attrs={'placeholder': 'Email Address'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if AuthUserModel.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('confirm_password'):
            raise forms.ValidationError("Passwords do not match.")
        return cleaned


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))


class ProfileForm(forms.ModelForm):
    class Meta:
        model  = AuthUserModel
        fields = ['full_name', 'email', 'bio', 'profile_picture']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model  = TaskModel
        fields = ['title', 'description', 'category', 'priority', 'due_date', 'status', 'attachment', 'reminder_time']
        widgets = {
            'due_date':     forms.DateInput(attrs={'type': 'date'}),
            'reminder_time': forms.DateTimeLocalInput() if hasattr(forms, 'DateTimeLocalInput') else forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description':  forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['reminder_time'].widget = forms.DateTimeInput(attrs={'type': 'datetime-local'})
        self.fields['reminder_time'].required = False


class CategoryForm(forms.ModelForm):
    class Meta:
        model  = Category
        fields = ['name']


class PasswordChangeForm(forms.Form):
    old_password     = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Current Password'}))
    new_password     = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'New Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm New Password'}))

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('new_password') != cleaned.get('confirm_password'):
            raise forms.ValidationError("New passwords do not match.")
        if len(cleaned.get('new_password', '')) < 6:
            raise forms.ValidationError("Password must be at least 6 characters.")
        return cleaned
