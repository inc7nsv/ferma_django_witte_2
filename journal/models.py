from django.conf import settings
from django.db import models
from django.urls import reverse

from .navigation import SECTIONS


class Article(models.Model):
    section = models.CharField(
        "Раздел",
        max_length=12,
        choices=[(key, value[0]) for key, value in SECTIONS.items()],
    )
    slug = models.SlugField("Код материала", unique=True)
    title = models.CharField("Заголовок", max_length=150)
    summary = models.CharField("Краткое описание", max_length=280)
    body = models.TextField("Текст")
    date = models.DateField("Дата публикации")
    published = models.BooleanField("Опубликовано", default=True)
    image = models.CharField(
        "Иллюстрация",
        max_length=20,
        blank=True,
        choices=[
            ("barn", "Амбары у поля"),
            ("fields", "Поля на закате"),
            ("farm", "Люди в поле"),
            ("apples", "Яблоки"),
            ("carrots", "Морковь"),
            ("eggs", "Яйца"),
            ("tomatoes", "Томаты"),
        ],
    )

    class Meta:
        ordering = ["-date", "pk"]
        verbose_name = "материал"
        verbose_name_plural = "материалы"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        page = reverse("section", args=[self.section])
        return f"{page}?read={self.slug}#{self.slug}"


class Conversation(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    subject = models.CharField("Тема обращения", max_length=100)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        permissions = [
            ("answer_visitors", "Может отвечать посетителям"),
            ("register_visitors", "Может зарегистрировать посетителя"),
        ]

    def __str__(self):
        return self.subject


class Message(models.Model):
    conversation = models.ForeignKey(
        Conversation, related_name="messages", on_delete=models.CASCADE
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE
    )
    text = models.TextField("Сообщение", max_length=3000)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created", "pk"]
