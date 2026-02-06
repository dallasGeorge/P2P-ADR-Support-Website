from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from unittest.mock import patch
from .admin import MemberAdmin
from django.contrib.admin.sites import AdminSite




User = get_user_model()

class MemberTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.register_url = reverse('register')
        self.login_url = reverse('login')



    def test_create_user(self):
       #hcp create
        user = User.objects.create_user(
            username='testuser', 
            email='test@example.com', 
            password='password123',
            role='hcp'
        )
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.role, 'hcp')
        self.assertFalse(user.is_approved)
        self.assertTrue(user.check_password('password123'))

    def test_create_superuser(self):
        #super user flags
        admin_user = User.objects.create_superuser(
            username='admin', 
            email='admin@example.com', 
            password='password123'
        )
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)
        self.assertTrue(admin_user.is_active)
        self.assertTrue(admin_user.is_approved)



    def test_register_view_get(self):
        #test register page load
        response = self.client.get(self.register_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "members/register.html")

    def test_register_submission_success(self):
        #test succesful register submission load
        data = {
            'username': 'newdoctor',
            'email': 'doc@test.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'password1': 'securepass123',
            'password2': 'securepass123',
            'role': 'hcp',
            'specialty': 'Cardiology'
        }
        response = self.client.post(self.register_url, data)
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "members/register_pending.html")
        
        #test if register is in database and not approved yet
        user = User.objects.get(username='newdoctor')
        self.assertFalse(user.is_active)
        self.assertFalse(user.is_approved)
        self.assertEqual(user.role, 'hcp')

    def test_register_password_mismatch(self):
        #password missmatch test
        data = {
            'username': 'badpass',
            'email': 'bad@test.com',
            'first_name': 'Bad',
            'last_name': 'Pass',
            'password1': 'pass1',
            'password2': 'pass2',
            'role': 'hcp'
        }
        response = self.client.post(self.register_url, data)
        
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertIn("Passwords do not match", form.non_field_errors())


    
    def test_login_approved_user(self):
        #test login success
        user = User.objects.create_user(
            username='approved_user', 
            password='password123', 
            role='hcp',
            is_approved=True,
            is_active=True
        )
        
        response = self.client.post(reverse('login'), {
            'username': 'approved_user',
            'password': 'password123'
        })
        #redirect to case list
        self.assertEqual(response.status_code, 302)

    def test_login_unapproved_user(self):
        #test login fail unapproved
        user = User.objects.create_user(
            username='unapproved_user', 
            password='password123', 
            role='hcp',
            is_approved=False,
            is_active=False
        )
        
        response = self.client.post(reverse('login'), {
            'username': 'unapproved_user',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid username or password")

    #admin tests

    def test_admin_approve_action(self):


        user = User.objects.create_user(username='to_approve', password='pw', is_approved=False, is_active=False)
        
        #test aprove
        ma = MemberAdmin(User, AdminSite())
        ma.approve_users(None, User.objects.filter(username='to_approve'))
        
        user.refresh_from_db()
        self.assertTrue(user.is_approved)
        self.assertTrue(user.is_active)