import pytest
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from django.core.cache import cache
from flights.models import Destination

@pytest.mark.django_db
class TestDestinationViews:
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
    def destinations(self):
        return [
            Destination.objects.create(name="Paris"),
            Destination.objects.create(name="Tokyo")
        ]

    def test_destination_list_readonly(self, api_client, destinations):
        url = "/api/destinations/"
        response = api_client.get(url)
        assert response.status_code == 200
        assert len(response.data) == len(destinations)
        assert "name" in response.data[0]

    def test_admin_can_create_destination(self, api_client, admin_user):
        api_client.force_authenticate(user=admin_user)
        url = "/api/admin-destinations/"
        response = api_client.post(url, {"name": "London"}, format='json')
        assert response.status_code == 201
        assert Destination.objects.filter(name="London").exists()
        assert cache.get("cached_destinations") is None

    def test_non_admin_cannot_create_destination(self, api_client, normal_user):
        api_client.force_authenticate(user=normal_user)
        url = "/api/admin-destinations/"
        response = api_client.post(url, {"name": "London"})
        assert response.status_code == 403

    def test_admin_can_update_destination(self, api_client, admin_user, destinations):
        api_client.force_authenticate(user=admin_user)
        destination = destinations[0]
        url = f"/api/admin-destinations/{destination.id}/"
        response = api_client.patch(url, {"name": "Barcelona"}, format='json')
        assert response.status_code == 200
        destination.refresh_from_db()
        assert destination.name == "Barcelona"
        assert cache.get("cached_destinations") is None

    def test_admin_can_delete_destination(self, api_client, admin_user, destinations):
        api_client.force_authenticate(user=admin_user)
        destination = destinations[0]
        url = f"/api/admin-destinations/{destination.id}/"
        response = api_client.delete(url)
        assert response.status_code == 204
        assert not Destination.objects.filter(id=destination.id).exists()
        assert cache.get("cached_destinations") is None

    def test_cached_destinations_endpoint_uses_cache(self, api_client, destinations):
        cache.set("cached_destinations", [{"id": 1, "name": "Cached City"}])
        url = "/api/destinations-cached/"
        response = api_client.get(url)
        assert response.status_code == 200
        assert response.data[0]["name"] == "Cached City"

    def test_cached_destinations_endpoint_populates_cache(self, api_client, destinations):
        cache.delete("cached_destinations")
        url = "/api/destinations-cached/"
        response = api_client.get(url)
        assert response.status_code == 200
        assert cache.get("cached_destinations") is not None
        assert response.data[0]["name"] == destinations[0].name
