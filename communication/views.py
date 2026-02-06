from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import CaseMessage
from cases.models import Case

#internal chat
@login_required
def send_internal_message(request, case_id):
    if request.method == "POST":
        case = get_object_or_404(Case, id=case_id)
        msg_text = request.POST.get('message')
        
        #ensure that user is manager or board
        if request.user.role in ['manager', 'board'] and msg_text:
            CaseMessage.objects.create(case=case,sender=request.user,message=msg_text)
    return redirect('case-detail', case_id=case_id)