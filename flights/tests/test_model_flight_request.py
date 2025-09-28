import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone
from flights.models import Destination, FlightRequest

User = get_user_model()

@pytest.mark.django_db
class TestFlightRequestModel:

    @pytest.fixture
    def user(self, username="user"):
        count = User.objects.filter(username=username).count()
        if count:
            username = f"{username}{count+1}"
        return User.objects.create_user(username=username, password="password")

    @pytest.fixture
    def destination(self):
        return Destination.objects.create(name="Paris")

    def test_create_flight_request(self, user, destination):
        fr = FlightRequest.objects.create(
            owner=user,
            destination=destination,
            travel_date=timezone.localdate() + timezone.timedelta(days=1)
        )
        assert fr.id is not None
        assert fr.status == FlightRequest.Status.PENDING
        assert fr.operator_notes is None
        assert str(fr) == f"Solicitud {fr.id} - {user.username}"

    def test_travel_date_in_past_raises_validation_error(self, user, destination):
        fr = FlightRequest(
            owner=user,
            destination=destination,
            travel_date=timezone.localdate() - timezone.timedelta(days=1)
        )
        with pytest.raises(ValidationError) as e:
            fr.clean()
        assert "La fecha de viaje no puede estar en el pasado." in str(e.value)

    def test_approve_sets_status_reserved_and_notes(self, user, destination):
        fr = FlightRequest.objects.create(
            owner=user,
            destination=destination,
            travel_date=timezone.localdate() + timezone.timedelta(days=1)
        )
        fr.approve(notes="Approved by admin")
        fr.refresh_from_db()
        assert fr.status == FlightRequest.Status.RESERVED
        assert fr.operator_notes == "Approved by admin"

    def test_reject_sets_status_rejected_and_notes(self, user, destination):
        fr = FlightRequest.objects.create(
            owner=user,
            destination=destination,
            travel_date=timezone.localdate() + timezone.timedelta(days=1)
        )
        fr.reject(notes="Rejected due to availability")
        fr.refresh_from_db()
        assert fr.status == FlightRequest.Status.REJECTED
        assert fr.operator_notes == "Rejected due to availability"
