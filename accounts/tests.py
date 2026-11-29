from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Profile


class AccountRegistrationTests(TestCase):

    def test_student_can_register(self):
        response = self.client.post(reverse('register'), {
            'username': 'student1',
            'email': 'student1@example.com',
            'role': 'STUDENT',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='student1').exists())

        profile = Profile.objects.get(user__username='student1')
        self.assertEqual(profile.role, 'STUDENT')

    def test_teacher_can_register(self):
        response = self.client.post(reverse('register'), {
            'username': 'teacher1',
            'email': 'teacher1@example.com',
            'role': 'TEACHER',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertRedirects(response, reverse('login'))

        profile = Profile.objects.get(user__username='teacher1')
        self.assertEqual(profile.role, 'TEACHER')

    def test_registration_rejects_duplicate_username(self):
        User.objects.create_user(
            username='existinguser',
            email='existing@example.com',
            password='StrongPass123!'
        )

        response = self.client.post(reverse('register'), {
            'username': 'existinguser',
            'email': 'new@example.com',
            'role': 'STUDENT',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username='existinguser').count(), 1)

    def test_registration_rejects_invalid_password_confirmation(self):
        response = self.client.post(reverse('register'), {
            'username': 'student2',
            'email': 'student2@example.com',
            'role': 'STUDENT',
            'password1': 'StrongPass123!',
            'password2': 'DifferentPass123!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='student2').exists())


class AccountAuthenticationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='teststudent',
            email='student@example.com',
            password='StrongPass123!'
        )

        Profile.objects.create(
            user=self.user,
            role='STUDENT'
        )

    def test_user_can_login(self):
        response = self.client.post(reverse('login'), {
            'username': 'teststudent',
            'password': 'StrongPass123!',
        })

        self.assertRedirects(
            response,
            reverse('dashboard'),
            fetch_redirect_response=False
        )

    def test_user_can_logout(self):
        self.client.login(
            username='teststudent',
            password='StrongPass123!'
        )

        response = self.client.post(reverse('logout'))

        self.assertEqual(response.status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_student_cannot_access_teacher_dashboard(self):
        self.client.login(
            username='teststudent',
            password='StrongPass123!'
        )

        response = self.client.get(reverse('teacher_dashboard'))

        self.assertRedirects(
            response,
            reverse('dashboard'),
            fetch_redirect_response=False
        )

    def test_profile_requires_login(self):
        response = self.client.get(reverse('profile'))

        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
