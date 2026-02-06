from django import forms
from .models import Member

class RegisterForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=30)
    specialty = forms.CharField(max_length=100, required=False)
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=Member.ROLE_CHOICES)
    
    class Meta:
        model = Member
        fields = ["username", "email"]

    def clean(self):
        cleaned = super().clean()
        if cleaned["password1"] != cleaned["password2"]:
            raise forms.ValidationError("Passwords do not match")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.is_active = False
        user.is_approved = False
        user.role = self.cleaned_data["role"]
        user.first_name = self.cleaned_data["first_name"]   
        user.last_name = self.cleaned_data["last_name"]
        user.specialty = self.cleaned_data["specialty"]
        
        if commit:
            user.save()
        return user
