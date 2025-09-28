from django.test import TestCase
from django.db import IntegrityError
from ..models import Destination
from django.utils import timezone

class DestinationModelTest(TestCase):

    def setUp(self):
        self.dest1 = Destination.objects.create(name="Paris")
        self.dest2 = Destination.objects.create(name="London")

    def test_create_destination(self):
        dest = Destination.objects.create(name="Tokyo")
        self.assertEqual(dest.name, "Tokyo")
        self.assertIsNotNone(dest.created_at)

    def test_name_uniqueness(self):
        with self.assertRaises(IntegrityError):
            Destination.objects.create(name="Paris")

    def test_str_method(self):
        self.assertEqual(str(self.dest1), "Paris")
        self.assertEqual(str(self.dest2), "London")

    def test_created_at_auto_now_add(self):
        now = timezone.now()
        self.assertLessEqual(self.dest1.created_at, now)
        self.assertLessEqual(self.dest2.created_at, now)

    def test_ordering_by_name(self):
        destinations = Destination.objects.all()
        names = [d.name for d in destinations]
        self.assertEqual(names, sorted(names))
