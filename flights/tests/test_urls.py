import pytest
from django.urls import reverse, resolve
from rest_framework.test import APIClient
from rest_framework import status
from flights.views import cached_destinations, current_user

@pytest.mark.django_db
class TestUrls:
    @pytest.fixture
    def api_client(self):
        return APIClient()

    def test_current_user_url_resolves(self):
        url = reverse("current-user")
        view = resolve(url)
        assert view.func == current_user

    def test_destinations_cached_url_resolves(self):
        url = reverse("destinations-cached")
        view = resolve(url)
        assert view.func == cached_destinations

    def test_routers_urls_resolve(self):
        destinations_url = reverse("destinations-list")
        admin_destinations_url = reverse("admin-destinations-list")
        flight_requests_url = reverse("flight-requests-list")

        assert destinations_url
        assert admin_destinations_url
        assert flight_requests_url

    def test_get_destinations_list(self, api_client):
        url = reverse("destinations-list")
        response = api_client.get(url)
        assert response.status_code in (status.HTTP_200_OK, status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED)

    def test_get_admin_destinations_list(self, api_client):
        url = reverse("admin-destinations-list")
        response = api_client.get(url)
        assert response.status_code in (status.HTTP_200_OK, status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED)

    def test_get_flight_requests_list(self, api_client):
        url = reverse("flight-requests-list")
        response = api_client.get(url)
        assert response.status_code in (status.HTTP_200_OK, status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED)

    def test_get_current_user(self, api_client):
        url = reverse("current-user")
        response = api_client.get(url)
        assert response.status_code in (status.HTTP_200_OK, status.HTTP_401_UNAUTHORIZED)

    def test_get_destinations_cached(self, api_client):
        url = reverse("destinations-cached")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
