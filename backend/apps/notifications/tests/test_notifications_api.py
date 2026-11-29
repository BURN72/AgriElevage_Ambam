import pytest
from django.urls import reverse

from apps.accounts.tests.factories import UserFactory
from apps.notifications.models import Notification, NotificationChannel


def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestNotificationsList:
    def test_authentication_is_required(self, api_client):
        response = api_client.get(reverse("notifications-list"))
        assert response.status_code == 401

    def test_user_sees_only_own_notifications(self, api_client):
        me = UserFactory()
        other = UserFactory()
        Notification.objects.create(
            user=me,
            channel=NotificationChannel.IN_APP,
            notification_type="low_stock:1",
            message="Stock bas",
        )
        Notification.objects.create(
            user=other,
            channel=NotificationChannel.IN_APP,
            notification_type="low_stock:2",
            message="Stock bas",
        )

        response = auth_client(api_client, me).get(reverse("notifications-list"))
        assert response.status_code == 200
        assert response.data["count"] == 1
        assert response.data["results"][0]["notification_type"] == "low_stock:1"


@pytest.mark.django_db
class TestNotificationsRead:
    def test_mark_notification_as_read(self, api_client):
        user = UserFactory()
        notification = Notification.objects.create(
            user=user,
            channel=NotificationChannel.IN_APP,
            notification_type="low_stock:1",
            message="Stock bas",
        )
        response = auth_client(api_client, user).post(
            reverse("notifications-read", args=[notification.id])
        )
        assert response.status_code == 204
        notification.refresh_from_db()
        assert notification.is_read is True

    def test_cannot_mark_someone_else_notification(self, api_client):
        mine = UserFactory()
        other = UserFactory()
        notification = Notification.objects.create(
            user=other,
            channel=NotificationChannel.IN_APP,
            notification_type="low_stock:1",
            message="Stock bas",
        )
        response = auth_client(api_client, mine).post(
            reverse("notifications-read", args=[notification.id])
        )
        assert response.status_code == 404
