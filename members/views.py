from django.shortcuts import render, redirect
from .forms import RegisterForm
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.contrib.auth import logout


class MemberLoginView(LoginView):
    template_name = "members/login.html"

    def dispatch(self, request, *args, **kwargs):
        if self.request.user.is_authenticated:
            return redirect("case-list")
        return super().dispatch(request, *args, **kwargs)
    

    def get_success_url(self):
        user = self.request.user
        if not user.is_approved:
            logout(self.request)
            return self.request.path + "?error=not_approved"
        return super().get_success_url()
    


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, "members/register_pending.html")
    else:
        form = RegisterForm()

    return render(request, "members/register.html", {"form": form})
