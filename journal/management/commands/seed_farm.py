import json
import secrets
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from journal.models import Article, Conversation, Message


class Command(BaseCommand):
    help = "Загрузить материалы и настроить права сотрудников фермы."

    def add_arguments(self, parser):
        parser.add_argument(
            "--demo-users",
            action="store_true",
            help="Создать локальные учебные кабинеты и вывести пароли.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["demo_users"] and settings.PUBLIC_HOST:
            raise CommandError("Учебные кабинеты предназначены для localhost.")
        source = Path(__file__).resolve().parents[2] / "data" / "articles.json"
        articles = json.loads(source.read_text(encoding="utf-8"))
        for item in articles:
            Article.objects.get_or_create(slug=item.pop("slug"), defaults=item)
        team, _ = Group.objects.get_or_create(name="Сотрудники фермы")
        team.permissions.add(
            *Permission.objects.filter(
                content_type__app_label="journal",
                codename__in=[
                    "add_article",
                    "change_article",
                    "view_article",
                    "answer_visitors",
                    "register_visitors",
                ],
            )
        )
        if options["demo_users"]:
            self.create_demo_users(team)
        self.stdout.write(f"Материалов в базе: {Article.objects.count()}.")

    def create_demo_users(self, team):
        credentials = []
        for name in ("visitor", "editor"):
            if User.objects.filter(username=name).exists():
                continue
            password = secrets.token_urlsafe(12)
            user = User.objects.create_user(
                username=name, password=password, is_staff=(name == "editor")
            )
            if user.is_staff:
                user.groups.add(team)
            credentials.append(f"{name}  {password}")
        if credentials:
            credentials_path = settings.BASE_DIR / "local-access.txt"
            with credentials_path.open("a", encoding="utf-8") as output:
                output.write("\n".join(credentials) + "\n")
            self.stdout.write(
                f"Локальные пароли записаны в {credentials_path.name}"
            )
        if len(credentials) == 2:
            visitor = User.objects.get(username="visitor")
            editor = User.objects.get(username="editor")
            thread = Conversation.objects.create(
                owner=visitor, subject="Где встречаемся перед прогулкой?"
            )
            Message.objects.create(
                conversation=thread,
                author=visitor,
                text="Мы впервые на ферме. Куда подойти от ворот?",
            )
            Message.objects.create(
                conversation=thread,
                author=editor,
                text="Здравствуйте! Подойдите к скамье у красного амбара.",
            )
