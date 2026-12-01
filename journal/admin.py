from django.contrib import admin

from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "section", "date", "published")
    list_filter = ("section", "published")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}
