from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):
    def test_register_creates_user_and_signs_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertRedirects(response, reverse("blogs:home"))
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_login(self):
        User.objects.create_user(
            username="alice", password="UserPass123!"
        )
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "alice", "password": "UserPass123!"},
        )
        self.assertRedirects(response, reverse("blogs:home"))