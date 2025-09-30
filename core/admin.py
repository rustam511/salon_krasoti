from django.contrib import admin
from .models import Client, Master, Service, Appointment


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "created_at")
    search_fields = ("full_name", "phone")


@admin.register(Master)
class MasterAdmin(admin.ModelAdmin):
    list_display = ("full_name", "specialty", "created_at")
    search_fields = ("full_name", "specialty")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_min", "price")
    filter_horizontal = ("masters",)
    search_fields = ("name",)
    list_editable = ("duration_min", "price")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("start_time", "client", "master", "service", "attended")
    list_filter = ("master", "service", "start_time", "attended")
    search_fields = ("client__full_name", "master__full_name", "service__name", "comment")
    autocomplete_fields = ("client", "master", "service")
    date_hierarchy = "start_time"

