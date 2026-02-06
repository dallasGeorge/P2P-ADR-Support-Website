from django.urls import path
from .views import register
from members.views import MemberLoginView
urlpatterns = [
    path("register/", register, name="register"),
    
    path('login/', MemberLoginView.as_view(), name='login'),
]
