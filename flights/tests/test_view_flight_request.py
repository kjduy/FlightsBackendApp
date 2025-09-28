import pytest
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from django.utils import timezone
from flights.models import FlightRequest, Destination
from datetime import timedelta

@pytest.mark.django_db
class TestFlightRequestViewSet:
    @pytest.fixture
    def api_client(self):
        return APIClient()

    @pytest.fixture
    def admin_user(self, username="admin"):
        count = User.objects.filter(username=username).count()
        if count:
            username = f"{username}{count+1}"
        return User.objects.create_superuser(username=username, password="password")

    @pytest.fixture
    def normal_user(self, username="user"):
        count = User.objects.filter(username=username).count()
        if count:
            username = f"{username}{count+1}"
        return User.objects.create_user(username=username, password="password")

    @pytest.fixture
    def destination(self):
        return Destination.objects.create(name="Paris")

    @pytest.fixture
    def pending_request(self, normal_user, destination):
        return FlightRequest.objects.create(
            owner=normal_user,
            destination=destination,
            travel_date=timezone.localdate() + timedelta(days=3),
            status="pending"
        )

    @pytest.fixture
    def reserved_request(self, normal_user, destination):
        return FlightRequest.objects.create(
            owner=normal_user,
            destination=destination,
            travel_date=timezone.localdate() + timedelta(days=3),
            status="reserved"
        )

    def test_create_flight_request(self, api_client, normal_user, destination):
        api_client.force_authenticate(user=normal_user)
        url = "/api/flight-requests/"
        data = {"destination_id": destination.id, "travel_date": str(timezone.localdate() + timedelta(days=5))}
        response = api_client.post(url, data, format='json')
        assert response.status_code == 201
        assert FlightRequest.objects.filter(owner=normal_user).exists()

    def test_queryset_filter_by_status(self, api_client, normal_user, pending_request, reserved_request):
        api_client.force_authenticate(user=normal_user)
        url = "/api/flight-requests/?status=pending"
        response = api_client.get(url)
        assert response.status_code == 200
        assert all(r["status"] == "pending" for r in response.data)

    def test_mark_reserved_admin(self, api_client, admin_user, pending_request):
        api_client.force_authenticate(user=admin_user)
        url = f"/api/flight-requests/{pending_request.id}/mark-reserved/"
        response = api_client.post(url, {"operator_notes": "Test notes"}, format='json')
        pending_request.refresh_from_db()
        assert response.status_code == 200
        assert pending_request.status == "reserved"
        assert pending_request.operator_notes == "Test notes"

    def test_mark_reserved_non_admin_forbidden(self, api_client, normal_user, pending_request):
        api_client.force_authenticate(user=normal_user)
        url = f"/api/flight-requests/{pending_request.id}/mark-reserved/"
        response = api_client.post(url)
        assert response.status_code == 403

    def test_mark_reserved_wrong_status(self, api_client, admin_user, reserved_request):
        api_client.force_authenticate(user=admin_user)
        url = f"/api/flight-requests/{reserved_request.id}/mark-reserved/"
        response = api_client.post(url)
        assert response.status_code == 400

    def test_reject_admin(self, api_client, admin_user, pending_request):
        api_client.force_authenticate(user=admin_user)
        url = f"/api/flight-requests/{pending_request.id}/reject/"
        response = api_client.post(url, {"operator_notes": "Rejected"}, format='json')
        pending_request.refresh_from_db()
        assert response.status_code == 200
        assert pending_request.status == "rejected"
        assert pending_request.operator_notes == "Rejected"

    def test_reject_non_admin_forbidden(self, api_client, normal_user, pending_request):
        api_client.force_authenticate(user=normal_user)
        url = f"/api/flight-requests/{pending_request.id}/reject/"
        response = api_client.post(url)
        assert response.status_code == 403

    def test_reject_wrong_status(self, api_client, admin_user, reserved_request):
        api_client.force_authenticate(user=admin_user)
        url = f"/api/flight-requests/{reserved_request.id}/reject/"
        response = api_client.post(url)
        assert response.status_code == 400
