from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Category, Post


class PortfolioAcceptanceTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_superuser("owner", "owner@example.com", "OwnerDemo123!")
        self.category = Category.objects.create(name="Testing")
        self.draft = Post.objects.create(title="A private draft", excerpt="Draft", content="draft content", category=self.category, author=self.owner, status="DRAFT")
        self.published = Post.objects.create(title="A public post", excerpt="Public", content="x" * 120, category=self.category, author=self.owner, status="PUBLISHED")

    def test_visitor_cannot_write_posts(self):
        response = self.client.post("/api/posts/", {"title": "hack"})
        self.assertEqual(response.status_code, 401)

    def test_registration_is_missing(self):
        self.assertEqual(self.client.post("/api/auth/register/").status_code, 404)

    def test_drafts_are_hidden_from_visitors(self):
        self.assertEqual(self.client.get("/api/posts/").data["count"], 1)
        self.assertEqual(self.client.get(f"/api/posts/{self.draft.slug}/").status_code, 404)

    def test_like_is_a_toggle(self):
        path = f"/api/posts/{self.published.slug}/like/"
        first = self.client.post(path, HTTP_X_VISITOR_ID="abc")
        second = self.client.post(path, HTTP_X_VISITOR_ID="abc")
        self.assertEqual((first.data["liked"], first.data["likes_count"]), (True, 1))
        self.assertEqual((second.data["liked"], second.data["likes_count"]), (False, 0))

    def test_owner_can_filter_posts_by_status(self):
        self.client.force_authenticate(user=self.owner)
        self.assertEqual(self.client.get("/api/posts/?status=DRAFT").data["count"], 1)
        self.assertEqual(self.client.get("/api/posts/?status=PUBLISHED").data["count"], 1)
        self.assertEqual(self.client.get("/api/posts/?status=all").data["count"], 2)

    def test_owner_can_update_a_draft_status(self):
        self.client.force_authenticate(user=self.owner)
        self.draft.content = "x" * 120
        self.draft.save(update_fields=["content"])
        response = self.client.patch(
            f"/api/posts/{self.draft.slug}/", {"status": "PUBLISHED"}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "PUBLISHED")
