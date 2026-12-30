from rest_framework import serializers

from .domain.citizen_status import CitizenStatus

SIGNAL_CHOICES = ["live", "stale"]
TRIP_STATUS_CHOICES = ["scheduled", "active", "paused", "finished", "cancelled", "unassigned_trip"]


class PublicUnitSerializer(serializers.Serializer):
    unit_id = serializers.IntegerField()
    label = serializers.CharField()
    route_name = serializers.CharField()
    lat = serializers.FloatField(allow_null=True)
    lng = serializers.FloatField(allow_null=True)
    last_signal_at = serializers.DateTimeField(allow_null=True)
    signal = serializers.ChoiceField(choices=SIGNAL_CHOICES, help_text="`stale`: la posición ya no es vigente")


class ZoneStatusSerializer(serializers.Serializer):
    zone_id = serializers.IntegerField()
    zone_name = serializers.CharField()
    route_id = serializers.IntegerField(allow_null=True, help_text="Ruta que atiende la zona; con ella se pide su trazado")
    route_name = serializers.CharField(allow_null=True)
    zone_lat = serializers.FloatField(allow_null=True, help_text="Centro de la zona, para centrar el mapa")
    zone_lng = serializers.FloatField(allow_null=True)
    status = serializers.ChoiceField(choices=[s.value for s in CitizenStatus])
    eta_minutes = serializers.IntegerField(allow_null=True, help_text="Estimación aproximada, no una promesa de horario")
    window_start = serializers.CharField(allow_null=True, help_text="Inicio del horario de la ruta (HH:MM)")
    window_end = serializers.CharField(allow_null=True, help_text="Fin del horario de la ruta (HH:MM)")
    last_signal_at = serializers.DateTimeField(allow_null=True)
    unit = PublicUnitSerializer(allow_null=True)


class PositionInSerializer(serializers.Serializer):
    lat = serializers.FloatField(min_value=-90, max_value=90)
    lng = serializers.FloatField(min_value=-180, max_value=180)
    recorded_at = serializers.DateTimeField(help_text="Cuándo tomó el teléfono la posición")
    accuracy_m = serializers.FloatField(required=False, min_value=0, allow_null=True)


class PositionBatchSerializer(serializers.Serializer):
    positions = PositionInSerializer(many=True, allow_empty=False, max_length=500)


class IngestResultSerializer(serializers.Serializer):
    received = serializers.IntegerField()
    accepted = serializers.IntegerField()
    rejected = serializers.IntegerField()


class TripProgressSerializer(serializers.Serializer):
    zones_done = serializers.IntegerField()
    zones_total = serializers.IntegerField()
    next_zone_name = serializers.CharField(allow_null=True, help_text="La siguiente zona por alcanzar, o nulo al terminar")


class AdminTripRowSerializer(serializers.Serializer):
    unit_label = serializers.CharField()
    route_name = serializers.CharField()
    operator_name = serializers.CharField()
    status = serializers.ChoiceField(choices=TRIP_STATUS_CHOICES)
    progress_done = serializers.IntegerField()
    progress_total = serializers.IntegerField()
    last_signal_at = serializers.DateTimeField(allow_null=True)
    signal = serializers.ChoiceField(choices=SIGNAL_CHOICES, allow_null=True)


class AdminSummarySerializer(serializers.Serializer):
    active_trips = serializers.IntegerField()
    transmitting = serializers.IntegerField()
    no_signal = serializers.IntegerField()
    incidents_today = serializers.IntegerField()


class AdminActiveTripsSerializer(serializers.Serializer):
    summary = AdminSummarySerializer()
    trips = AdminTripRowSerializer(many=True)
