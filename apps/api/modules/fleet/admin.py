from django.contrib import admin
from modules.access.public import RoleScopedAdmin

from .models import Assignment, Route, RouteZone, Schedule, Unit, Zone


@admin.register(Unit)
class UnitAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("label", "is_active")
    list_filter = ("is_active",)
    search_fields = ("label",)


class RouteZoneInline(RoleScopedAdmin, admin.TabularInline):
    model = RouteZone
    extra = 1
    ordering = ("stop_order",)


class ScheduleInline(RoleScopedAdmin, admin.TabularInline):
    model = Schedule
    extra = 0


@admin.register(Route)
class RouteAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("name", "is_active", "has_path")

    @admin.display(boolean=True, description="Tiene trazado")
    def has_path(self, obj) -> bool:
        return obj.path is not None

    search_fields = ("name",)
    inlines = [RouteZoneInline, ScheduleInline]


@admin.register(Zone)
class ZoneAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("name", "lat", "lng", "radius_m", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Assignment)
class AssignmentAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("date", "route", "unit", "operator")
    list_filter = ("date", "route")
    date_hierarchy = "date"
