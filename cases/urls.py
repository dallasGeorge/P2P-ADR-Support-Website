from django.urls import path
from .views import case_list, case_create, case_detail, case_status_update, case_add_note, case_manager_action

urlpatterns = [
    path("", case_list, name="case-list"),
    path("create/", case_create, name="case-create"),
    path("create/", case_create, name="case-create"),
    path("<int:case_id>/", case_detail, name="case-detail"),  
    path("<int:case_id>/status/<str:action>/", case_status_update, name="case-status-update"),
    path("<int:case_id>/add-note/", case_add_note, name="case-add-note"),
    path("<int:case_id>/action/", case_manager_action, name="case-manager-action"),
]
