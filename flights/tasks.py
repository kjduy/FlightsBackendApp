from datetime import timedelta
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import FlightRequest
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def notify_upcoming_flights(self):
    try:
        target_date = timezone.localdate() + timedelta(days=2)
        flights = FlightRequest.objects.filter(travel_date=target_date)

        if not flights.exists():
            logger.info("No se encontraron vuelos próximos para el %s", target_date)
            return "No hay vuelos para notificar."

        for flight in flights:
            if not flight.owner.email:
                logger.warning("Se omite el usuario %s: no tiene correo electrónico configurado.", flight.owner.username)
                continue

            send_mail(
                subject="Recordatorio de vuelo próximo",
                message=f"Hola {flight.owner.username}, tu vuelo está programado dentro de 2 días.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[flight.owner.email],
                fail_silently=False,
            )
            logger.info("Notificación enviada a %s para el vuelo %s", flight.owner.email, flight.id)

        return f"Se enviaron notificaciones para {flights.count()} vuelos."

    except Exception as exc:
        logger.error("Error al notificar vuelos próximos: %s", exc)
        raise self.retry(exc=exc)
