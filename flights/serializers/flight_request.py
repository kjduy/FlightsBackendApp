from rest_framework import serializers
from ..models import FlightRequest, Destination
from .destination import DestinationSerializer
from django.utils import timezone


class FlightRequestSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source="owner.username", read_only=True)
    destination = DestinationSerializer(read_only=True)
    destination_id = serializers.PrimaryKeyRelatedField(
        queryset=Destination.objects.all(),
        write_only=True,
        source="destination"
    )

    class Meta:
        model = FlightRequest
        fields = [
            "id", "owner", "destination", "destination_id",
            "travel_date", "status", "created_at", "operator_notes"
        ]
        read_only_fields = ["id", "owner", "destination", "status", "created_at"]

    def validate_travel_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("La fecha de viaje no puede estar en el pasado.")
        return value

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep["destination_id"] = instance.destination.id
        return rep
