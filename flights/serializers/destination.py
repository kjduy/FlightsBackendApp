from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from ..models import Destination


class DestinationSerializer(serializers.ModelSerializer):
    name = serializers.CharField(
        validators=[
            UniqueValidator(
                queryset=Destination.objects.all(),
                message="Ya existe un destino con este nombre."
            )
        ]
    )

    class Meta:
        model = Destination
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]
