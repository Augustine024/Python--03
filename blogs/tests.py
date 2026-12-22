from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogPostTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(
            username="alice", password="UserPass123!"
        )
        self.bob = User.objects.create_user(
            username="bob", password="UserPass123!"
        )
        self.post = BlogPost.objects.create(
            title="Alice post", text="Alice body", owner=self.alice
        )

    def test_home_is_public(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alice post")

    def test_new_post_requires_login(self):
        response = self.client.get(reverse("blogs:new_post"))
        self.assertEqual(response.status_code, 302)

    def test_new_post_assigns_owner(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("blogs:new_post"),
            {"title": "New post", "text": "New body"},
        )
        self.assertRedirects(response, reverse("blogs:home"))
        self.assertEqual(
            BlogPost.objects.get(title="New post").owner, self.alice
        )

    def test_owner_can_edit(self):
        self.client.force_login(self.alice)
        url = reverse("blogs:edit_post", args=[self.post.id])
        response = self.client.post(
            url, {"title": "Edited", "text": "Edited body"}
        )
        self.assertRedirects(response, reverse("blogs:home"))
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Edited")

    def test_non_owner_cannot_edit(self):
        self.client.force_login(self.bob)
        url = reverse("blogs:edit_post", args=[self.post.id])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.post(
                url, {"title": "Hacked", "text": "Hacked"}
            ).status_code,
            404,
        )
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Alice post")