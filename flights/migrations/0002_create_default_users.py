from django.db import migrations
from django.contrib.auth.models import User

def create_default_users(apps, schema_editor):
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpassword123'
        )

    if not User.objects.filter(username='operador').exists():
        User.objects.create_user(
            username='operador',
            email='operador@example.com',
            password='operatorpassword123',
            is_staff=True,
            is_superuser=False
        )

    if not User.objects.filter(username='cliente').exists():
        User.objects.create_user(
            username='cliente',
            email='cliente@example.com',
            password='clientpassword123',
            is_staff=False,
            is_superuser=False
        )

class Migration(migrations.Migration):

    dependencies = [
        ('flights', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_default_users),
    ]
