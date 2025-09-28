from django.test import TestCase
from flights.models import Destination
from flights.serializers.destination import DestinationSerializer

class DestinationSerializerTest(TestCase):

    def setUp(self):
        self.destination = Destination.objects.create(name="Quito")
        self.serializer = DestinationSerializer(instance=self.destination)

    def test_serialization_fields(self):
        data = self.serializer.data
        self.assertEqual(set(data.keys()), {"id", "name", "created_at"})
        self.assertEqual(data["name"], self.destination.name)
        self.assertIsNotNone(data["id"])
        self.assertIsNotNone(data["created_at"])

    def test_create_destination_valid_data(self):
        data = {"name": "Guayaquil"}
        serializer = DestinationSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        destination = serializer.save()
        self.assertEqual(destination.name, "Guayaquil")
        self.assertIsNotNone(destination.created_at)

    def test_create_destination_missing_name(self):
        data = {}
        serializer = DestinationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)
