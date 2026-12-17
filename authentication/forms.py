from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import MemberProfile


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150)
    middle_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField(
        required=True,
        help_text="Use an active email address you can access.",
    )
    department = forms.ChoiceField(choices=MemberProfile.DEPARTMENTS)

    class Meta:
        model = User
        fields = ("first_name", "middle_name", "last_name", "department", "username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control", "placeholder": field.label})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            MemberProfile.objects.create(
                user=user,
                middle_name=self.cleaned_data["middle_name"],
                department=self.cleaned_data["department"],
            )
        return user
