from rest_framework import serializers

from .models import ContentCategory, ContentTip, DropOffPoint


class CategorySerializer(serializers.ModelSerializer):
    examples = serializers.SerializerMethodField()

    class Meta:
        model = ContentCategory
        fields = ["id", "name", "slug", "color", "description", "examples"]

    def get_examples(self, obj) -> list[str]:
        return [line.strip() for line in obj.examples.splitlines() if line.strip()]


class TipSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentTip
        fields = ["id", "title", "body", "topic", "icon"]


class TipsResponseSerializer(serializers.Serializer):
    tip_of_the_day = TipSerializer(allow_null=True)
    tips = TipSerializer(many=True)


class DropOffPointSerializer(serializers.ModelSerializer):
    class Meta:
        model = DropOffPoint
        fields = ["id", "name", "address", "accepts", "lat", "lng"]
