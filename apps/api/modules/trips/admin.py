from django.contrib import admin
from modules.access.public import RoleScopedAdmin

from .models import Incident, Trip


class IncidentInline(RoleScopedAdmin, admin.TabularInline):
    model = Incident
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Trip)
class TripAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("date", "unit", "route", "operator", "status", "started_at", "finished_at")
    list_filter = ("status", "date", "route")
    date_hierarchy = "date"
    inlines = [IncidentInline]


@admin.register(Incident)
class IncidentAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("created_at", "trip", "kind")
    list_filter = ("kind",)
