from django.apps import AppConfig


class VehicleUsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'vehicle_users'
    verbose_name = 'Vehicle Users'

    def ready(self):
        import vehicle_users.signals
