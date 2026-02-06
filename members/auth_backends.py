from django.contrib.auth.backends import ModelBackend

class ApprovedUserBackend(ModelBackend):
    def user_can_authenticate(self, user):
        return user.is_active and user.is_approved
