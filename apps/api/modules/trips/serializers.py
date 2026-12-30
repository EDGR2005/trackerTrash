from rest_framework import serializers

from .models import Incident, Trip


class TripSerializer(serializers.ModelSerializer):
    route_name = serializers.CharField(source="route.name", read_only=True)
    unit_label = serializers.CharField(source="unit.label", read_only=True)

    class Meta:
        model = Trip
        fields = ["id", "date", "status", "route_name", "unit_label", "started_at", "finished_at"]
        read_only_fields = fields


class IncidentCreateSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=Incident.Kind.choices)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, default="")


class IncidentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = ["id", "kind", "note", "created_at"]
        read_only_fields = fields


class AssignmentSerializer(serializers.Serializer):
    date = serializers.DateField()
    route_name = serializers.CharField()
    unit_label = serializers.CharField()
    zones_count = serializers.IntegerField()
    window_start = serializers.CharField(allow_null=True)
    window_end = serializers.CharField(allow_null=True)
    trip = TripSerializer(allow_null=True)
