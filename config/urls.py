from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Луговое · управление фермой"
admin.site.site_title = "Редакция фермы"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("journal.urls")),
]
