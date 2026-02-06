from django.urls import path
from . import views

urlpatterns = [
    path('case/<int:case_id>/message/', views.send_internal_message, name='send-internal-message'),
]