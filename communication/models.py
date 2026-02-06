from django.db import models
from cases.models import Case
from members.models import Member
# Create your models here.

class CaseMessage(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE)
    sender = models.ForeignKey(Member, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

def can_view_case(user, case):
    return user in [
        case.created_by,
        case.case_manager,
        case.assigned_board_member
    ]
