from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Vehicle_User
from .tasks import sync_vehicle_user_to_elasticsearch, delete_vehicle_user_from_elasticsearch

@receiver(post_save, sender=Vehicle_User)
def sync_vehicle_user_to_elasticsearch_signal(sender, instance, created, **kwargs):
        sync_vehicle_user_to_elasticsearch.delay(instance.id)

@receiver(post_delete, sender=Vehicle_User)
def delete_vehicle_user_from_elasticsearch_signal(sender, instance, **kwargs):
    delete_vehicle_user_from_elasticsearch.delay(instance.id)