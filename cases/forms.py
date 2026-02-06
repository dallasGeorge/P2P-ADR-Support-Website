from django import forms
from .models import Case

class CaseForm(forms.ModelForm):
    class Meta:
        model = Case
        fields = ["drug_name", "adverse_effect", "patient_context", "patient_age", "patient_sex", "comorbidities", "notes"]
        widgets = {
            "drug_name": forms.TextInput(attrs={"class": "form-control"}),
            "adverse_effect": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "patient_context": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "patient_age": forms.NumberInput(attrs={"class": "form-control"}),
            "patient_sex": forms.Select(attrs={"class": "form-select"}),
            "comorbidities": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

        
class CaseNoteForm(forms.Form):
    new_note = forms.CharField(
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Add a new note"}),
        label="Add Note"
    )