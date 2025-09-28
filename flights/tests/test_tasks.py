import pytest
from unittest.mock import patch
from django.utils import timezone
from datetime import timedelta
from flights.models import FlightRequest, Destination
from flights.tasks import notify_upcoming_flights
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
class TestNotifyUpcomingFlights:

    @pytest.fixture
    def user(self, username="user"):
        count = User.objects.filter(username=username).count()
        if count:
            username = f"{username}{count+1}"
        return User.objects.create_user(username=username, password="password", email="test@test.com")

    @pytest.fixture
    def destination(self):
        return Destination.objects.create(name="Paris")

    @pytest.fixture
    def flight_two_days_later(self, user, destination):
        return FlightRequest.objects.create(
            owner=user,
            destination=destination,
            travel_date=timezone.localdate() + timedelta(days=2)
        )

    @patch("flights.tasks.send_mail")
    def test_send_mail_for_upcoming_flight(self, mock_send_mail, flight_two_days_later):
        result = notify_upcoming_flights()
        mock_send_mail.assert_called_once()
        assert "Se enviaron notificaciones" in result

    @patch("flights.tasks.send_mail")
    def test_skip_user_without_email(self, mock_send_mail, flight_two_days_later, user):
        user.email = ""
        user.save()
        result = notify_upcoming_flights()
        mock_send_mail.assert_not_called()
        assert "No hay vuelos" not in result

    @patch("flights.tasks.send_mail")
    def test_no_flights_to_notify(self, mock_send_mail):
        FlightRequest.objects.all().delete()
        result = notify_upcoming_flights()
        mock_send_mail.assert_not_called()
        assert result == "No hay vuelos para notificar."
