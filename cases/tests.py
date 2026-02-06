from django.test import TestCase, Client

from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Case
from .forms import CaseForm, CaseNoteForm

#member class needed for testing
User = get_user_model()

class CaseTests(TestCase):

    def setUp(self):
        self.client = Client()

        # hcp
        self.hcp_user = User.objects.create_user(
            username='hcp_test', 
            password='password123', 
            role='hcp', 
            is_approved=True #approved by admin
        )
        
        #case manger
        self.manager_user = User.objects.create_user(
            username='manager_test', 
            password='password123', 
            role='manager',
            is_approved=True
        )
        
        #board member
        self.board_user = User.objects.create_user(
            username='board_test', 
            password='password123', 
            role='board',
            is_approved=True
        )

        #case manager
        self.other_manager = User.objects.create_user(
            username='manager_test2',
            password='password123',
            role='manager',
            is_approved=True
        )

        #case by hcp test
        self.case = Case.objects.create(
            created_by=self.hcp_user,
            drug_name="Test Drug",
            adverse_effect="Headache",
            patient_context="test patient content",
            patient_age=30,
            patient_sex="male",
            status="submitted"
        )

    #test forms
    def test_case_form_valid(self):
        data = {
            "drug_name": "Aspirin",
            "adverse_effect": "Nausea",
            "patient_context": "Patient conntext test",
            "patient_age": 45,
            "patient_sex": "female",
            "comorbidities": "None",
            "notes": "Initial note"
        }
        form = CaseForm(data=data)
        self.assertTrue(form.is_valid())

    def test_case_form_invalid(self):
        #missing required
        data = {"patient_age": 45}
        form = CaseForm(data=data)
        self.assertFalse(form.is_valid())

    def test_case_note_form(self):
        data = {"new_note": "This is a new note."}
        form = CaseNoteForm(data=data)
        self.assertTrue(form.is_valid())




    #view tests

    def test_case_create_view_access_hcp(self):
        self.client.login(username='hcp_test', password='password123')
        response = self.client.get(reverse('case-create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cases/case_create.html') #success if response is 200

    def test_case_create_view_access_manager_denied(self):
        self.client.login(username='manager_test', password='password123')
        response = self.client.get(reverse('case-create'))
        self.assertEqual(response.status_code, 302) 
        self.assertRedirects(response, reverse('case-list')) #since case managers cant create cases response 302

    def test_case_create_submission(self):
        self.client.login(username='hcp_test', password='password123')
        data = {
            "drug_name": "New Drug test",
            "adverse_effect": "te est",
            "patient_context": "test context",
            "patient_age": 50,
            "patient_sex": "male",
            "comorbidities": "teeest",
            "notes": "test note"
        }
        response = self.client.post(reverse('case-create'), data)
        self.assertRedirects(response, reverse('case-list'))
        
        #check db entry
        new_case = Case.objects.filter(drug_name="New Drug test").first()
        self.assertIsNotNone(new_case)
        self.assertEqual(new_case.created_by, self.hcp_user)
        self.assertEqual(new_case.status, 'submitted')


    #test hcp seeing their cases
    def test_case_list_hcp_filtering(self):
        #case by other user
        other_hcp = User.objects.create_user(
            username='hcp_test2', 
            password='pw', 
            role='hcp', 
            is_approved=True
        )
        Case.objects.create(
            created_by=other_hcp, drug_name="drug testt 2", adverse_effect="trwe", 
            patient_context="trwe", patient_age=20, patient_sex="female", status="submitted"
        )

        self.client.login(username='hcp_test', password='password123')
        response = self.client.get(reverse('case-list'))
        
        #hcp test cant see other hcp cases
        self.assertContains(response, "Test Drug")
        self.assertNotContains(response, "drug testt 2")  #and should not contain cases from other hcp user

    def test_case_list_manager_view_all(self):
        #manager should see all cases
        self.client.login(username='manager_test', password='password123')
        response = self.client.get(reverse('case-list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Drug")

    def test_case_list_stats_context(self):
        #stats calc 1 case submitted by hcp
        self.client.login(username='manager_test', password='password123')
        response = self.client.get(reverse('case-list'))
        stats = response.context['stats']
        self.assertEqual(stats['submitted'], 1)
        self.assertEqual(stats['total'], 1)



    def test_case_detail_manager_assign_board(self):
        #case manager assigning board member test
        self.client.login(username='manager_test', password='password123')
        
        data = {'action': 'assign_board','board_member': self.board_user.id}
        
        url = reverse('case-detail', args=[self.case.id])
        self.client.post(url, data)
        
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, 'assigned')
        self.assertEqual(self.case.assigned_board_member, self.board_user)

    def test_case_detail_board_answer(self):
        #board member answering case test

        #first needs to be assigned to him
        self.case.assigned_board_member = self.board_user
        self.case.status = 'assigned'
        self.case.save()

        self.client.login(username='board_test', password='password123')
        data = {'action': 'answer','answer': 'This is test.'}
        
        url = reverse('case-detail', args=[self.case.id])
        self.client.post(url, data)
        
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, 'answered')
        self.assertIn("This is test.", self.case.notes)




    def test_manager_action_collaborate(self): #assigning case manager
        self.case.case_manager = self.manager_user
        self.case.save()

        self.client.login(username='manager_test', password='password123')
        
        data = {
            'action': 'collaborate',
            'collab_id': self.other_manager.id
        }
        
        url = reverse('case-manager-action', args=[self.case.id])
        self.client.post(url, data)
        
        self.case.refresh_from_db()
        self.assertEqual(self.case.case_manager, self.other_manager)

    def test_manager_action_request_clarification(self): #asking for clarification
        self.case.case_manager = self.manager_user
        self.case.save()

        self.client.login(username='manager_test', password='password123')
        data = {
            'action': 'request_clarification',
            'query': 'test clar'
        }
        url = reverse('case-manager-action', args=[self.case.id])
        self.client.post(url, data)
        
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, 'clarification_requested')
        self.assertIn("test clar", self.case.notes)




    def test_case_add_note(self): #hcp adding note
        self.client.login(username='hcp_test', password='password123')
        data = {'new_note': 'test note'}
        url = reverse('case-add-note', args=[self.case.id])
        
        self.client.post(url, data)
        self.case.refresh_from_db()
        self.assertIn('test note', self.case.notes)

    def test_case_status_update_close(self): #test closing case
        self.client.login(username='hcp_test', password='password123')
        url = reverse('case-status-update', kwargs={'case_id': self.case.id, 'action': 'close'})
        
        self.client.get(url)
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, 'closed')

    def test_case_status_update_reopen(self): #test openning case
        self.case.status = 'closed'
        self.case.save()

        self.client.login(username='hcp_test', password='password123')
        url = reverse('case-status-update', kwargs={'case_id': self.case.id, 'action': 'reopen'})
        
        self.client.get(url)
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, 'submitted')

