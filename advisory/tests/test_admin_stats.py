from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model


class AdminStatsViewTests(TestCase):
    def test_anonymous_redirects_to_admin_login(self):
        url = reverse('advisory:admin_stats')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/admin/login/', resp['Location'])

    def test_staff_user_sees_stats_context(self):
        User = get_user_model()
        user = User.objects.create_user(username='staff', password='pass')
        user.is_staff = True
        user.save()
        self.client.force_login(user)
        url = reverse('advisory:admin_stats')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        # Ensure expected context variables are present
        self.assertIn('contacts_count', resp.context)
        self.assertIn('models', resp.context)
        self.assertIn('sample_crop', resp.context)
        self.assertIn('sample_fert', resp.context)
