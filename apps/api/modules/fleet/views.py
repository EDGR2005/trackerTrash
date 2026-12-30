from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from modules.access.public import IsAdminRole
from shared.errors import AppError

from . import selectors, services
from .serializers import (
    RouteDetailSerializer,
    RoutePathPublicSerializer,
    RoutePathRequestSerializer,
    RouteSummarySerializer,
    ZoneSerializer,
)


class ZoneSearchView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[OpenApiParameter("query", str, description="Parte del nombre de la colonia o zona")],
        responses=ZoneSerializer(many=True), tags=["Público"], summary="Buscar colonia o zona",
    )
    def get(self, request):
        query = request.query_params.get("query", "").strip()[:80]
        return Response(ZoneSerializer(selectors.search_zones(query), many=True).data)


class RoutePathView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(responses=RoutePathPublicSerializer, tags=["Público"], summary="Trazado de una ruta")
    def get(self, request, route_id: int):
        route = selectors.get_route(route_id)
        if route is None or not route.is_active:
            raise AppError("La ruta no existe", "not_found")
        response = Response(RoutePathPublicSerializer(
            {"route_id": route.id, "route_name": route.name, "path": route.path}
        ).data)
        # El trazado casi nunca cambia: se puede guardar unos minutos en lugar de pedirlo en cada actualización.
        response["Cache-Control"] = "public, max-age=300"
        return response


class AdminRoutesView(APIView):
    permission_classes = [IsAdminRole]

    @extend_schema(responses=RouteSummarySerializer(many=True), tags=["Administración"],
                   summary="Rutas y si tienen trazado")
    def get(self, request):
        return Response(RouteSummarySerializer(selectors.routes_overview(), many=True).data)


class AdminRouteDetailView(APIView):
    permission_classes = [IsAdminRole]

    @extend_schema(responses=RouteDetailSerializer, tags=["Administración"],
                   summary="Una ruta con sus zonas y su trazado")
    def get(self, request, route_id: int):
        detail = selectors.route_detail(route_id)
        if detail is None:
            raise AppError("La ruta no existe", "not_found")
        return Response(RouteDetailSerializer(detail).data)


class AdminRoutePathView(APIView):
    permission_classes = [IsAdminRole]

    @extend_schema(request=RoutePathRequestSerializer, responses=RouteDetailSerializer, tags=["Administración"],
                   summary="Guardar o borrar el trazado de una ruta")
    def put(self, request, route_id: int):
        data = RoutePathRequestSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        detail = services.set_route_path(route_id, data.validated_data["path"])
        return Response(RouteDetailSerializer(detail).data)
