from ..models.flight_request import FlightRequest
from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from django.core.cache import cache

from ..models import Destination
from ..serializers import DestinationSerializer

class DestinationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Destination.objects.all()
    serializer_class = DestinationSerializer
    permission_classes = [permissions.AllowAny]


class DestinationAdminViewSet(viewsets.ModelViewSet):
    queryset = Destination.objects.all()
    serializer_class = DestinationSerializer
    permission_classes = [permissions.IsAdminUser]

    def perform_create(self, serializer):
        instance = serializer.save()
        cache.delete("cached_destinations")
        return instance

    def perform_update(self, serializer):
        instance = serializer.save()
        cache.delete("cached_destinations")
        return instance

    def perform_destroy(self, instance):
        if FlightRequest.objects.filter(destination=instance).exists():
            raise ValidationError("No se puede eliminar: ya existen vuelos asociados a este destino")

        instance.delete()
        cache.delete("cached_destinations")


@api_view(['GET'])
def cached_destinations(request):
    data = cache.get("cached_destinations")
    if not data:
        destinations = Destination.objects.all()
        data = DestinationSerializer(destinations, many=True).data
        cache.set("cached_destinations", data, timeout=3600)
    return Response(data)
