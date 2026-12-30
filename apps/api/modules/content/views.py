from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import selectors
from .models import ContentTip
from .serializers import CategorySerializer, DropOffPointSerializer, TipsResponseSerializer

TAG = ["Público"]


class _PublicView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]


class GuideView(_PublicView):
    @extend_schema(responses=CategorySerializer(many=True), tags=TAG, summary="Guía de separación de residuos")
    def get(self, request):
        return Response(CategorySerializer(selectors.guide(), many=True).data)


class TipsView(_PublicView):
    @extend_schema(
        parameters=[OpenApiParameter("topic", str, enum=[c for c, _ in ContentTip.Topic.choices],
                                     description="Filtrar por tema")],
        responses=TipsResponseSerializer, tags=TAG, summary="Tips ambientales y tip del día",
    )
    def get(self, request):
        topic = request.query_params.get("topic") or None
        valid = {c for c, _ in ContentTip.Topic.choices}
        if topic is not None and topic not in valid:
            topic = None
        data = {"tip_of_the_day": selectors.tip_of_the_day(timezone.localdate()), "tips": selectors.tips(topic)}
        return Response(TipsResponseSerializer(data).data)


class DropOffPointsView(_PublicView):
    @extend_schema(responses=DropOffPointSerializer(many=True), tags=TAG, summary="Puntos de acopio")
    def get(self, request):
        return Response(DropOffPointSerializer(selectors.drop_off_points(), many=True).data)
