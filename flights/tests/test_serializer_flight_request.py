from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from ..models import Destination, FlightRequest
from ..serializers.flight_request import FlightRequestSerializer

User = get_user_model()


class FlightRequestSerializerTest(TestCase):

    def setUp(self, username="user"):
        count = User.objects.filter(username=username).count()
        if count:
            username = f"{username}{count+1}"
        self.user = User.objects.create_user(username=username, password="password")
        self.destination = Destination.objects.create(name="Paris")
        self.future_date = timezone.localdate() + timezone.timedelta(days=10)
        self.flight_request = FlightRequest.objects.create(
            owner=self.user,
            destination=self.destination,
            travel_date=self.future_date
        )
        self.serializer = FlightRequestSerializer(self.flight_request)

    def test_serialization_fields(self):
        data = self.serializer.data
        expected_fields = {
            "id", "owner", "destination", "destination_id",
            "travel_date", "status", "created_at", "operator_notes"
        }
        self.assertEqual(set(data.keys()), expected_fields)
        self.assertEqual(data["destination_id"], self.destination.id)

    def test_missing_destination_id(self):
        data = {"travel_date": str(self.future_date)}
        serializer = FlightRequestSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("destination_id", serializer.errors)

    def test_travel_date_in_past(self):
        past_date = timezone.localdate() - timezone.timedelta(days=1)
        data = {"travel_date": str(past_date), "destination_id": self.destination.id}
        serializer = FlightRequestSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("travel_date", serializer.errors)

    def test_valid_data(self):
        data = {"travel_date": str(self.future_date), "destination_id": self.destination.id}
        serializer = FlightRequestSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        flight = serializer.save(owner=self.user)
        self.assertEqual(flight.destination, self.destination)
        self.assertEqual(flight.owner, self.user)
