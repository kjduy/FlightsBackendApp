from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from .destination import Destination

class FlightRequest(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", _("Pendiente")
        RESERVED = "reserved", _("Reservado")
        REJECTED = "rejected", _("Rechazado")

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="flight_requests",
        verbose_name=_("Propietario")
    )
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name="flight_requests",
        verbose_name=_("Destino")
    )
    travel_date = models.DateField(verbose_name=_("Fecha de viaje"))
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_("Estado")
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Fecha de creación"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Última actualización"))
    operator_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Notas del operador"),
        help_text=_("Notas opcionales agregadas por el operador.")
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Solicitud de vuelo")
        verbose_name_plural = _("Solicitudes de vuelo")

    def __str__(self):
        return f"Solicitud {self.id} - {self.owner.username}"

    def clean(self):
        if self.travel_date < timezone.localdate():
            raise ValidationError(_("La fecha de viaje no puede estar en el pasado."))

    def approve(self, notes: str = ""):
        self.status = self.Status.RESERVED
        self.operator_notes = notes
        self.save(update_fields=["status", "operator_notes", "updated_at"])

    def reject(self, notes: str = ""):
        self.status = self.Status.REJECTED
        self.operator_notes = notes
        self.save(update_fields=["status", "operator_notes", "updated_at"])
