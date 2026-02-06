from django.db import models
from members.models import Member

class Case(models.Model):
    STATUS_CHOICES = (
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('answered', 'Answered'),
        ('closed', 'Closed'),
    )

    created_by = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='submitted_cases')
    assigned_board_member = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True,related_name='assigned_cases')
    case_manager = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True,related_name='managed_cases')

    drug_name = models.CharField(max_length=255)
    adverse_effect = models.TextField()
    patient_context = models.TextField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    patient_age = models.PositiveIntegerField()
    patient_sex = models.CharField(max_length=10, choices=[('male','Male'), ('female','Female'), ('other','Other')])
    comorbidities = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)