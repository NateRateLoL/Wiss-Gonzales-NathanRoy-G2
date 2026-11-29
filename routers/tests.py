from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from accounts.models import Profile
from .models import Router


class RouterSelectionTests(TestCase):

    def setUp(self):
        # Create a student account and profile.
        self.user = User.objects.create_user(
            username='teststudent',
            password='TestPassword123!'
        )

        self.profile = Profile.objects.create(
            user=self.user,
            role='STUDENT'
        )

        # Create available router.
        self.router = Router.objects.create(
            name='Student Router',
            location='Library',
            max_capacity=10,
            connected_users=0,
            is_available=True
        )

        self.dashboard_url = reverse('router_dashboard')
        self.client.login(
            username='teststudent',
            password='TestPassword123!'
        )

    def test_dashboard_displays_routers(self):
        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Student Router')

    def test_user_can_select_available_router(self):
        response = self.client.post(self.dashboard_url, {
            'action': 'select',
            'router_id': self.router.id
        })

        self.profile.refresh_from_db()
        self.router.refresh_from_db()

        self.assertRedirects(response, self.dashboard_url)
        self.assertEqual(self.profile.selected_router, self.router)
        self.assertEqual(self.router.connected_users, 1)

    def test_user_cannot_select_full_router(self):
        self.router.connected_users = 10
        self.router.save()

        response = self.client.post(self.dashboard_url, {
            'action': 'select',
            'router_id': self.router.id
        })

        self.profile.refresh_from_db()
        self.router.refresh_from_db()

        self.assertRedirects(response, self.dashboard_url)
        self.assertIsNone(self.profile.selected_router)
        self.assertEqual(self.router.connected_users, 10)

    def test_user_cannot_select_unavailable_router(self):
        self.router.is_available = False
        self.router.save()

        response = self.client.post(self.dashboard_url, {
            'action': 'select',
            'router_id': self.router.id
        })

        self.profile.refresh_from_db()
        self.router.refresh_from_db()

        self.assertRedirects(response, self.dashboard_url)
        self.assertIsNone(self.profile.selected_router)
        self.assertEqual(self.router.connected_users, 0)

    def test_user_cannot_select_nonexistent_router(self):
        response = self.client.post(self.dashboard_url, {
            'action': 'select',
            'router_id': 99999
        })

        self.profile.refresh_from_db()

        self.assertRedirects(response, self.dashboard_url)
        self.assertIsNone(self.profile.selected_router)

    def test_user_can_disconnect_from_router(self):
        self.router.connected_users = 1
        self.router.save()

        self.profile.selected_router = self.router
        self.profile.save()

        response = self.client.post(self.dashboard_url, {
            'action': 'disconnect'
        })

        self.profile.refresh_from_db()
        self.router.refresh_from_db()

        self.assertRedirects(response, self.dashboard_url)
        self.assertIsNone(self.profile.selected_router)
        self.assertEqual(self.router.connected_users, 0)

    def test_selecting_same_router_does_not_increase_count(self):
        self.router.connected_users = 1
        self.router.save()

        self.profile.selected_router = self.router
        self.profile.save()

        response = self.client.post(self.dashboard_url, {
            'action': 'select',
            'router_id': self.router.id
        })

        self.router.refresh_from_db()

        self.assertRedirects(response, self.dashboard_url)
        self.assertEqual(self.router.connected_users, 1)

    def test_switching_routers_updates_counts(self):
        old_router = self.router

        old_router.connected_users = 1
        old_router.save()

        self.profile.selected_router = old_router
        self.profile.save()

        new_router = Router.objects.create(
            name='Teacher Router',
            location='Faculty Room',
            max_capacity=10,
            connected_users=0,
            is_available=True
        )

        response = self.client.post(self.dashboard_url, {
            'action': 'select',
            'router_id': new_router.id
        })

        self.profile.refresh_from_db()
        old_router.refresh_from_db()
        new_router.refresh_from_db()

        self.assertRedirects(response, self.dashboard_url)
        self.assertEqual(self.profile.selected_router, new_router)
        self.assertEqual(old_router.connected_users, 0)
        self.assertEqual(new_router.connected_users, 1)


class RouterAccessTests(TestCase):

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('router_dashboard'))

        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
