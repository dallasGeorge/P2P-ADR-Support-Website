from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import CaseForm, CaseNoteForm
from .models import Case
from django.conf import settings
from django.utils import timezone
from members.models import Member


#creation of a case
@login_required
def case_create(request):
    if request.user.role != "hcp": #if not hcp return to case lists
        return redirect("case-list")

    if request.method == "POST":
        form = CaseForm(request.POST)
        if form.is_valid():
            case = form.save(commit=False)
            case.created_by = request.user
            case.status = "submitted"
            case.save()
            return redirect("case-list")
    else:
        form = CaseForm()

    return render(request, "cases/case_create.html", {"form": form})


#listing of cases
@login_required
def case_list(request):
    user = request.user
    if user.role not in ["hcp", "manager", "board"]:
        return redirect(settings.LOGIN_URL) 

    #get user role
    if user.role == "hcp":
        base_qs = Case.objects.filter(created_by=user)
    elif user.role == "manager":
        base_qs = Case.objects.all()
    elif user.role == "board":
        base_qs = Case.objects.filter(assigned_board_member=user)
    else:
        base_qs = Case.objects.none()

    #calc stats
    stats = {
        "submitted": base_qs.filter(status="submitted").count(),
        "assigned": base_qs.filter(status="assigned").count(),
        "answered": base_qs.filter(status="answered").count(),
        "closed": base_qs.filter(status="closed").count(),
        "total": base_qs.count()
    }

    #selection of sidenav filters
    status_filter = request.GET.get("status")

    if status_filter == "assigned_to_me":
        if user.role == "board":
            cases = base_qs.filter(assigned_board_member=user)
        elif user.role == "manager":
            cases = base_qs.filter(case_manager=user)
        else:
            cases = base_qs.none()

    elif status_filter in ["submitted", "assigned", "answered", "closed"]:
        cases = base_qs.filter(status=status_filter)
    else:
        cases = base_qs

    #assigned to me count for both roles board and manager
    if user.role == "board":
        stats["assigned_to_me"] = base_qs.filter(assigned_board_member=user).count()
    elif user.role == "manager":
        stats["assigned_to_me"] = base_qs.filter(case_manager=user).count()
    else:
        stats["assigned_to_me"] = 0


    return render(request, "cases/case_list.html", {
        "cases": cases, 
        "stats": stats,
        "current_filter": status_filter
    })



# openned case view
@login_required
def case_detail(request, case_id):
    case = get_object_or_404(Case, id=case_id)
    user = request.user
    note_form = CaseNoteForm()

    board_members = Member.objects.filter(role='board') 
    other_managers = Member.objects.filter(role='manager').exclude(id=user.id)


    #case manager actions    
    if request.method == "POST" and user.role == 'manager':
        action = request.POST.get('action')

        if action == 'collaborate':
            collab_id = request.POST.get('collab_manager')
            if collab_id:
                collab_user = Member.objects.get(id=collab_id)
                case.case_manager = collab_user
                case.save()       
        if action == 'assign_board':
            board_id = request.POST.get('board_member')
            if board_id:
                case.assigned_board_member = Member.objects.get(id=board_id)
                case.status = 'assigned'
                case.save()
        
        elif action == 'reject':
            reason = request.POST.get('reason')
            case.status = 'closed'
            case.notes += f"\n[Rejected]: {reason}"
            case.save()
            
        return redirect('case-detail', case_id=case.id)
    

    #board member actions
    if request.method == "POST" and user.role == 'board':
        action = request.POST.get('action')
        if action == 'answer':
            answer = request.POST.get('answer')
            case.notes += f"\n[Case answered by {user.username}]: {answer}"
            case.status = 'answered'
            case.save()
        return redirect('case-detail', case_id=case.id)
    

    return render(request, "cases/case_detail.html", {
        "case": case,
        "note_form": note_form,
        "other_managers": other_managers,
        "board_members": board_members,
    })



#case status handling
@login_required
def case_status_update(request, case_id, action):

    case = get_object_or_404(Case, id=case_id)
    
    if request.user != case.created_by:
        return redirect("case-list")

    if action == "close":
        case.status = "closed"
        case.save()
    elif action == "reopen":
        #reopen means that it has to get a new review cycle
        case.status = "submitted"
        case.assigned_board_member = None
        case.case_manager = None
        case.save()
        
    return redirect("case-detail", case_id=case.id)


#adding notes to case
@login_required
def case_add_note(request, case_id):
    case = get_object_or_404(Case, id=case_id)
    

    if request.method == "POST":
        form = CaseNoteForm(request.POST)
        if form.is_valid():
            new_text = form.cleaned_data['new_note']
            timestamp = timezone.now().strftime("%Y-%m-%d %H:%M")
            case.notes += f"\n\n[{timestamp} - {request.user.username}]: {new_text}"
            case.save()
            
    return redirect("case-detail", case_id=case.id)


#case manager actions/tools
@login_required
def case_manager_action(request, case_id):
    case = get_object_or_404(Case, id=case_id)
    
    if request.user != case.case_manager and request.user.role != "manager":
        return redirect("case-list")

    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "reject":
            case.status = "rejected"
            case.rejection_reason = request.POST.get("reason")
            case.save()
            
        elif action == "request_clarification":
            case.status = "clarification_requested"
            #ask for clarification note
            case.notes += f"\n\n[Clarification request]: {request.POST.get('query')}"
            case.save()

        elif action == "assign_board":
            board_member_id = request.POST.get("board_member")
            case.assigned_board_member = Member.objects.get(id=board_member_id)
            case.status = "assigned"
            case.save()

        elif action == "collaborate":
            collab_id = request.POST.get("collab_id")
            #assign case manager
            case.case_manager = Member.objects.get(id=collab_id)
            case.save()

    return redirect("case-detail", case_id=case.id)

#board member actions/tools
@login_required
def case_board_action(request, case_id):
    case = get_object_or_404(Case, id=case_id)
    
    if request.user != case.assigned_board_member:
        return redirect("case-list")

    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "answer":
            case.notes += f"\n\n[Final answer by {request.user.username}]: {request.POST.get('answer')}"
            case.status = "answered"
            case.save()

    return redirect("case-detail", case_id=case.id)