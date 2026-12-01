from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ConversationForm, MessageForm
from .models import Article, Conversation, Message
from .navigation import CONTACT_DETAILS, SECTIONS


def home(request):
    articles = Article.objects.filter(published=True)
    context = {
        "products": articles.filter(section="produce")[:3],
        "news": articles.filter(section="news")[:3],
    }
    return render(request, "journal/home.html", context)


def section(request, key):
    if key not in SECTIONS:
        raise Http404
    title, intro = SECTIONS[key]
    articles = Article.objects.filter(section=key, published=True)
    selected = request.GET.get("read", "")
    if selected and not articles.filter(slug=selected).exists():
        raise Http404
    return render(
        request,
        "journal/section.html",
        {
            "title": title,
            "intro": intro,
            "articles": articles,
            "current": key,
            "selected": selected,
        },
    )


def sitemap(request):
    articles = Article.objects.filter(published=True)
    groups = [
        (key, value[0], articles.filter(section=key))
        for key, value in SECTIONS.items()
    ]
    return render(request, "journal/sitemap.html", {"groups": groups})


def search(request):
    query = request.GET.get("q", "").strip()[:120]
    words = query.casefold().split()
    results = []
    if words:
        address = " ".join(f"{key}. {text}" for key, text in CONTACT_DETAILS)
        pages = [
            ("Главная", "Ферма Луговое", reverse("home")),
            (
                "Контакты",
                f"Часы работы, адрес, связь и самовывоз. {address}",
                reverse("contacts"),
            ),
            (
                "Личный кабинет",
                "Вход, регистрация, сообщения, обращения",
                reverse("account"),
            ),
            ("Карта сайта", "Все страницы и разделы", reverse("sitemap")),
        ]
        for key, (title, intro) in SECTIONS.items():
            pages.append((title, intro, reverse("section", args=[key])))
        for title, intro, url in pages:
            if all(word in f"{title} {intro}".casefold() for word in words):
                results.append((title, intro, url))
        for article in Article.objects.filter(published=True):
            content = f"{article.title} {article.summary} {article.body}"
            if all(word in content.casefold() for word in words):
                results.append(
                    (
                        article.title,
                        article.summary,
                        article.get_absolute_url(),
                    )
                )
    return render(
        request,
        "journal/search.html",
        {
            "title": "Поиск по сайту",
            "query": query,
            "results": results,
        },
    )


def signup(request):
    if request.user.is_authenticated:
        return redirect("account")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("account")
    return render(
        request,
        "journal/form.html",
        {
            "title": "Регистрация",
            "button": "Создать кабинет",
            "form": form,
        },
    )


@login_required
@permission_required("journal.register_visitors", raise_exception=True)
def register_visitor(request):
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        visitor = form.save()
        messages.success(request, f"Кабинет {visitor.username} создан.")
        return redirect("account")
    return render(
        request,
        "journal/form.html",
        {
            "title": "Новый посетитель",
            "button": "Создать кабинет",
            "form": form,
        },
    )


@login_required
def account(request):
    staff = request.user.has_perm("journal.answer_visitors")
    threads = Conversation.objects.select_related("owner")
    if not staff:
        threads = threads.filter(owner=request.user)
    form = ConversationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            thread = Conversation.objects.create(
                owner=request.user, subject=form.cleaned_data["subject"]
            )
            Message.objects.create(
                conversation=thread,
                author=request.user,
                text=form.cleaned_data["text"],
            )
        return redirect("conversation", pk=thread.pk)
    return render(
        request,
        "journal/account.html",
        {
            "title": "Личный кабинет",
            "threads": threads,
            "form": form,
            "staff": staff,
        },
    )


@login_required
def conversation(request, pk):
    threads = Conversation.objects.all()
    if not request.user.has_perm("journal.answer_visitors"):
        threads = threads.filter(owner=request.user)
    thread = get_object_or_404(threads, pk=pk)
    form = MessageForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        Message.objects.create(
            conversation=thread,
            author=request.user,
            text=form.cleaned_data["text"],
        )
        return redirect("conversation", pk=pk)
    return render(
        request,
        "journal/conversation.html",
        {
            "title": thread.subject,
            "thread": thread,
            "form": form,
            "letters": thread.messages.select_related("author"),
        },
    )
