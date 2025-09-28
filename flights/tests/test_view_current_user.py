import pytest
from rest_framework.test import APIClient
from django.contrib.auth.models import User

@pytest.mark.django_db
class TestCurrentUserView:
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
    def operator_user(self, username="operator"):
        count = User.objects.filter(username=username).count()
        if count:
            username = f"{username}{count+1}"
        return User.objects.create_user(username=username, password="password", is_staff=True)

    @pytest.fixture
    def normal_user(self, username="user"):
        count = User.objects.filter(username=username).count()
        if count:
            username = f"{username}{count+1}"
        return User.objects.create_user(username=username, password="password")

    def test_admin_user(self, api_client, admin_user):
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/current-user/")
        assert response.status_code == 200
        assert response.data.get('is_admin') == True
        assert response.data.get('is_operator') == False

    def test_operator_user(self, api_client, operator_user):
        api_client.force_authenticate(user=operator_user)
        response = api_client.get("/api/current-user/")
        assert response.status_code == 200
        assert response.data.get('is_admin') == False
        assert response.data.get('is_operator') == True

    def test_normal_user(self, api_client, normal_user):
        api_client.force_authenticate(user=normal_user)
        response = api_client.get("/api/current-user/")
        assert response.status_code == 200
        assert response.data.get('is_admin') == False
        assert response.data.get('is_operator') == False

    def test_unauthenticated_user(self, api_client):
        response = api_client.get("/api/current-user/")
        assert response.status_code == 200
        assert response.data == {
            "username": None,
            "is_admin": False,
            "is_operator": False,
        }
