from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import FlightRequest
from ..serializers import FlightRequestSerializer

class FlightRequestViewSet(viewsets.ModelViewSet):
    queryset = FlightRequest.objects.all().order_by("-created_at")
    serializer_class = FlightRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def get_queryset(self):
        qs = super().get_queryset()
        status_param = self.request.query_params.get("status")
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

    @action(detail=True, methods=["post"], url_path="mark-reserved")
    def mark_reserved(self, request, pk=None):
        flight_request = self.get_object()

        if not request.user.is_staff or not request.user.is_superuser:
            return Response({"detail": "No autorizado"}, status=status.HTTP_403_FORBIDDEN)

        if flight_request.status != "pending":
            return Response({"detail": "No se puede marcar en este estado"}, status=status.HTTP_400_BAD_REQUEST)

        notes = request.data.get("operator_notes", "")
        flight_request.status = "reserved"
        flight_request.operator_notes = notes
        flight_request.save()
        return Response({"detail": "Marcado como reservado con detalle"})

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        flight_request = self.get_object()

        if not request.user.is_staff or not request.user.is_superuser:
            return Response({"detail": "No autorizado"}, status=status.HTTP_403_FORBIDDEN)

        if flight_request.status != "pending":
            return Response({"detail": "No se puede rechazar en este estado"}, status=status.HTTP_400_BAD_REQUEST)

        notes = request.data.get("operator_notes", "")
        flight_request.status = "rejected"
        flight_request.operator_notes = notes
        flight_request.save()
        return Response({"detail": "Solicitud rechazada con detalle"})
