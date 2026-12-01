from io import StringIO

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Article, Conversation
from .navigation import SECTIONS


class FarmTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_farm", stdout=StringIO())
        cls.visitor = User.objects.create_user(
            "guest", password="Visitor-Farm42"
        )
        cls.other = User.objects.create_user("another")
        cls.editor = User.objects.create_user("staff", is_staff=True)
        cls.editor.groups.add(Group.objects.get(name="Сотрудники фермы"))

    def test_sections_and_article_links(self):
        for key in SECTIONS:
            articles = Article.objects.filter(section=key)
            self.assertEqual(articles.count(), 5)
            for article in articles:
                response = self.client.get(article.get_absolute_url())
                self.assertContains(response, article.title)
                self.assertContains(response, f'id="{article.slug}" open')

    def test_search_ignores_russian_letter_case(self):
        response = self.client.get(reverse("search"), {"q": "МоРкОвЬ"})
        self.assertContains(response, "Пучковая морковь")
        self.assertContains(
            self.client.get("/search/?q=Контакты"), "/contacts/"
        )
        self.assertContains(
            self.client.get("/search/?q=zzz"), "ничего не найдено"
        )

    def test_drafts_stay_private_and_reseed_preserves_edits(self):
        article = Article.objects.first()
        article.published = False
        article.title = "Правка редактора"
        article.save()
        call_command("seed_farm", stdout=StringIO())
        article.refresh_from_db()
        self.assertFalse(article.published)
        self.assertEqual(article.title, "Правка редактора")
        self.assertEqual(Article.objects.count(), 20)
        self.assertEqual(
            self.client.get(article.get_absolute_url()).status_code, 404
        )
        self.assertNotContains(self.client.get("/map/"), article.title)
        self.assertNotContains(
            self.client.get("/search/?q=Правка"), article.title
        )

    def test_sitemap_and_custom_404(self):
        self.assertContains(self.client.get("/map/"), "Карта сайта")
        for url in ("/unknown/", "/sections/missing/"):
            self.assertContains(
                self.client.get(url), "Страница не найдена", status_code=404
            )

    def test_private_conversation_and_staff_reply(self):
        self.client.force_login(self.visitor)
        self.client.post(
            "/account/", {"subject": "Прогулка", "text": "Когда сбор?"}
        )
        thread = Conversation.objects.get()
        url = reverse("conversation", args=[thread.pk])
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.post(url, {"text": "Ответ"}).status_code, 404
        )
        self.client.force_login(self.editor)
        self.assertContains(self.client.get("/account/"), "Прогулка")
        self.client.post(url, {"text": "Встречаемся у лавки."})
        self.client.force_login(self.visitor)
        self.assertContains(self.client.get(url), "Встречаемся у лавки.")
        self.assertEqual(thread.messages.count(), 2)

    def test_registration_and_staff_permissions(self):
        data = {
            "username": "newguest",
            "password1": "Green-Field-2026!",
            "password2": "Green-Field-2026!",
            "is_staff": "1",
        }
        self.assertRedirects(
            self.client.post("/account/signup/", data), "/account/"
        )
        self.assertFalse(User.objects.get(username="newguest").is_staff)
        self.assertEqual(
            self.client.get("/account/new-visitor/").status_code, 403
        )
        self.client.force_login(self.editor)
        data["username"] = "fromstaff"
        self.assertRedirects(
            self.client.post("/account/new-visitor/", data), "/account/"
        )
        self.assertFalse(User.objects.get(username="fromstaff").is_staff)
        self.assertTrue(self.editor.has_perm("journal.change_article"))
        self.assertFalse(self.editor.has_perm("auth.change_user"))
        self.assertEqual(
            self.client.get("/admin/journal/article/").status_code, 200
        )

    def test_login_and_logout(self):
        self.assertRedirects(
            self.client.get("/account/"), "/account/login/?next=/account/"
        )
        response = self.client.post(
            "/account/login/",
            {
                "username": "guest",
                "password": "Visitor-Farm42",
            },
        )
        self.assertRedirects(response, "/account/")
        self.assertRedirects(self.client.post("/account/logout/"), "/")
        self.assertEqual(self.client.get("/account/").status_code, 302)
