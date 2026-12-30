from rest_framework import serializers


class ZoneSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    lat = serializers.FloatField(allow_null=True, help_text="Centro de la zona, para centrar el mapa")
    lng = serializers.FloatField(allow_null=True)


class LineStringSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=["LineString"])
    coordinates = serializers.ListField(
        child=serializers.ListField(child=serializers.FloatField(), min_length=2, max_length=3),
        help_text="Puntos [longitud, latitud], en el orden de GeoJSON",
    )


class RoutePathPublicSerializer(serializers.Serializer):
    route_id = serializers.IntegerField()
    route_name = serializers.CharField()
    path = LineStringSerializer(allow_null=True, help_text="Nulo si la ruta todavía no tiene trazado")


class RouteSummarySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    is_active = serializers.BooleanField()
    zones_count = serializers.IntegerField()
    path_points = serializers.IntegerField(help_text="0 si no tiene trazado")
    path_length_m = serializers.IntegerField(help_text="Longitud del trazado en metros")


class RouteZonePointSerializer(serializers.Serializer):
    order = serializers.IntegerField(help_text="Posición de la zona en la ruta, desde 0")
    zone_id = serializers.IntegerField()
    name = serializers.CharField()
    lat = serializers.FloatField(allow_null=True)
    lng = serializers.FloatField(allow_null=True)


class RouteDetailSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    zones = RouteZonePointSerializer(many=True)
    path = LineStringSerializer(allow_null=True)
    path_points = serializers.IntegerField()
    path_length_m = serializers.IntegerField()


class RoutePathRequestSerializer(serializers.Serializer):
    path = serializers.JSONField(
        allow_null=True,
        help_text="LineString, Feature o FeatureCollection con una línea, o una lista de [longitud, latitud]. "
                  "Nulo borra el trazado.",
    )
