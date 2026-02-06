from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from cases.models import Case
from .models import CaseMessage
from .models import can_view_case
User = get_user_model()

class CommunicationTests(TestCase):

    def setUp(self):
        self.client = Client()
        # test members
        self.hcp_user = User.objects.create_user(username='hcp_user', password='password123', role='hcp', is_approved=True)
        self.manager_user = User.objects.create_user(username='manager_user', password='password123', role='manager', is_approved=True)
        self.board_user = User.objects.create_user(username='board_user', password='password123', role='board', is_approved=True)

        #test case
        self.case = Case.objects.create(
            created_by=self.hcp_user,
            drug_name="Test Drug",
            adverse_effect="Testing",
            patient_age=30,
            patient_sex="male",
            status="submitted"
        )
        
        self.message_url = reverse('send-internal-message', args=[self.case.id])

    #permission tests

    def test_send_message_as_manager_success(self):
        #case manager sends message
        self.client.login(username='manager_user', password='password123')
        data = {'message': 'Hello from Case Manager'}
        response = self.client.post(self.message_url, data)
        
        #redirects to case detail page
        self.assertRedirects(response, reverse('case-detail', args=[self.case.id]))
        
        #message in db
        self.assertTrue(CaseMessage.objects.filter(message='Hello from Case Manager').exists())

    def test_send_message_as_board_success(self):
        #board member sends message too
        self.client.login(username='board_user', password='password123')
        data = {'message': 'Hello from Board'}
        response = self.client.post(self.message_url, data)
        
        self.assertEqual(response.status_code, 302)
        self.assertTrue(CaseMessage.objects.filter(message='Hello from Board').exists())
    #hcp cant send messages
    def test_send_message_as_hcp_denied(self):
        self.client.login(username='hcp_user', password='password123')
        data = {'message': 'HCP trying to message'}
        response = self.client.post(self.message_url, data)
        
        self.assertFalse(CaseMessage.objects.filter(message='HCP trying to message').exists())



    def test_can_view_case_utility(self):
        #test can_view_case
        
        self.case.case_manager = self.manager_user
        self.case.assigned_board_member = self.board_user
        self.case.save()

        # Check permissions
        self.assertTrue(can_view_case(self.hcp_user, self.case))
        self.assertTrue(can_view_case(self.manager_user, self.case))
        self.assertTrue(can_view_case(self.board_user, self.case))
        
        #not involded user
        other_user = User.objects.create_user(username='other', password='pw', role='hcp')
        self.assertFalse(can_view_case(other_user, self.case))

