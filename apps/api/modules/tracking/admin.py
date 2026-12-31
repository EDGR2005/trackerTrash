from django.contrib import admin
from modules.access.public import RoleScopedAdmin

from .models import LastPosition, Position, TripProgress


class ReadOnlyAdmin(RoleScopedAdmin, admin.ModelAdmin):
    """Estas tablas las llena el sistema; en el panel solo se consultan."""

    change_roles = ()
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Position)
class PositionAdmin(ReadOnlyAdmin):
    list_display = ("recorded_at", "trip", "lat", "lng", "received_at")
    list_filter = ("trip__date",)
    raw_id_fields = ("trip",)


@admin.register(LastPosition)
class LastPositionAdmin(ReadOnlyAdmin):
    list_display = ("unit", "lat", "lng", "recorded_at")


@admin.register(TripProgress)
class TripProgressAdmin(ReadOnlyAdmin):
    list_display = ("trip", "current_zone_order", "updated_at")
