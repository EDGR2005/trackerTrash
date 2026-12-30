from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from modules.access.public import IsOperator
from modules.fleet import public as fleet
from shared.errors import AppError

from . import selectors, services
from .models import Trip
from .serializers import AssignmentSerializer, IncidentCreateSerializer, IncidentSerializer, TripSerializer

TAG = ["Operador"]


class AssignmentView(APIView):
    permission_classes = [IsOperator]

    @extend_schema(responses=AssignmentSerializer, tags=TAG, summary="Ruta y turno asignados para hoy")
    def get(self, request):
        today = timezone.localdate()
        assignment = fleet.assignment_for_operator(request.user.id, today)
        if assignment is None:
            raise AppError("No tienes una ruta asignada para hoy", "not_found")
        window = fleet.schedule_window(assignment.route_id, today.weekday())
        trip = Trip.objects.select_related("route", "unit").filter(unit=assignment.unit, date=today).first()
        data = {
            "date": today,
            "route_name": assignment.route.name,
            "unit_label": assignment.unit.label,
            "zones_count": len(fleet.route_zone_points(assignment.route_id)),
            "window_start": window[0].strftime("%H:%M") if window else None,
            "window_end": window[1].strftime("%H:%M") if window else None,
            "trip": trip,
        }
        return Response(AssignmentSerializer(data).data)


class StartTripView(APIView):
    permission_classes = [IsOperator]

    @extend_schema(request=None, responses=TripSerializer, tags=TAG, summary="Iniciar el recorrido de hoy")
    def post(self, request):
        trip = services.start_today_trip(request.user)
        return Response(TripSerializer(trip).data)


class _TripActionView(APIView):
    permission_classes = [IsOperator]
    service_call = None  # función del servicio que cambia el estado del recorrido

    def post(self, request, trip_id: int):
        trip = type(self).service_call(trip_id, request.user)
        trip = selectors.get_trip(trip.id)
        return Response(TripSerializer(trip).data)


class PauseTripView(_TripActionView):
    service_call = staticmethod(services.pause_trip)

    @extend_schema(request=None, responses=TripSerializer, tags=TAG, summary="Pausar el recorrido")
    def post(self, request, trip_id: int):
        return super().post(request, trip_id)


class ResumeTripView(_TripActionView):
    service_call = staticmethod(services.resume_trip)

    @extend_schema(request=None, responses=TripSerializer, tags=TAG, summary="Reanudar el recorrido")
    def post(self, request, trip_id: int):
        return super().post(request, trip_id)


class FinishTripView(_TripActionView):
    service_call = staticmethod(services.finish_trip)

    @extend_schema(request=None, responses=TripSerializer, tags=TAG, summary="Finalizar el recorrido")
    def post(self, request, trip_id: int):
        return super().post(request, trip_id)


class IncidentCreateView(APIView):
    permission_classes = [IsOperator]

    @extend_schema(request=IncidentCreateSerializer, responses={201: IncidentSerializer}, tags=TAG,
                   summary="Reportar una incidencia")
    def post(self, request, trip_id: int):
        data = IncidentCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        incident = services.report_incident(trip_id, request.user, data.validated_data["kind"], data.validated_data["note"])
        return Response(IncidentSerializer(incident).data, status=status.HTTP_201_CREATED)
