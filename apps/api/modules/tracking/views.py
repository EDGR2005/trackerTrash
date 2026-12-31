from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from modules.access.public import IsManagerOrAdmin, IsOperator
from modules.fleet import public as fleet
from modules.trips.public import get_trip
from shared.errors import AppError

from . import selectors, services
from .serializers import (
    AdminActiveTripsSerializer,
    IngestResultSerializer,
    PositionBatchSerializer,
    PublicUnitSerializer,
    TripProgressSerializer,
    ZoneStatusSerializer,
)


class ZoneStatusView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(responses=ZoneStatusSerializer, tags=["Público"], summary="Estado del servicio en una zona")
    def get(self, request, zone_id: int):
        zone = fleet.get_active_zone(zone_id)
        if zone is None:
            raise AppError("La zona no existe", "not_found")
        response = Response(ZoneStatusSerializer(selectors.get_zone_status(zone)).data)
        response["Cache-Control"] = "public, max-age=5"
        return response


class ActiveUnitsView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(responses=PublicUnitSerializer(many=True), tags=["Público"],
                   summary="Unidades activas con su última posición")
    def get(self, request):
        response = Response(PublicUnitSerializer(selectors.list_active_units(), many=True).data)
        response["Cache-Control"] = "public, max-age=5"
        return response


class PositionBatchView(APIView):
    permission_classes = [IsOperator]

    @extend_schema(request=PositionBatchSerializer, responses={202: IngestResultSerializer}, tags=["Operador"],
                   summary="Enviar posiciones (puede ser un lote)")
    def post(self, request, trip_id: int):
        data = PositionBatchSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        result = services.ingest_positions(trip_id, request.user, data.validated_data["positions"])
        out = IngestResultSerializer({"received": result.received, "accepted": result.accepted, "rejected": result.rejected})
        return Response(out.data, status=status.HTTP_202_ACCEPTED)


class TripProgressView(APIView):
    permission_classes = [IsOperator]

    @extend_schema(responses=TripProgressSerializer, tags=["Operador"], summary="Avance del recorrido por zonas")
    def get(self, request, trip_id: int):
        trip = get_trip(trip_id)
        if trip is None:
            raise AppError("El recorrido no existe", "not_found")
        if trip.operator_id != request.user.id:
            raise AppError("Este recorrido no es tuyo", "forbidden")
        return Response(TripProgressSerializer(selectors.trip_progress(trip)).data)


class AdminActiveTripsView(APIView):
    permission_classes = [IsManagerOrAdmin]

    @extend_schema(responses=AdminActiveTripsSerializer, tags=["Administración"],
                   summary="Recorridos de hoy con avance y señal")
    def get(self, request):
        return Response(AdminActiveTripsSerializer(selectors.admin_active_trips()).data)
