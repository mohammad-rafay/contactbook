from celery import shared_task
from .models import Vehicle_User
from core.settings import ELASTIC_CLIENT

@shared_task(bind=True, max_retries=3)
def sync_vehicle_user_to_elasticsearch(self, vehicle_user_id):
    try:
        vehicle_user = Vehicle_User.objects.get(id=vehicle_user_id)

        doc = {
            "name": vehicle_user.name,
            "email": vehicle_user.email,
            "mobile_number": vehicle_user.mobile_number,
            "vehicle_number": vehicle_user.vehicle_number,
            "created_at": vehicle_user.created_at.isoformat(),
        }

        ELASTIC_CLIENT.index(index="vehicle_users", id=vehicle_user.id, document=doc)

        return f"Vehicle user {vehicle_user.id} synced successfully"

    except Vehicle_User.DoesNotExist:
        ELASTIC_CLIENT.delete(index="vehicle_users", id=vehicle_user_id, ignore=[404])
        return f"Deleted missing vehicle user {vehicle_user_id} from Elasticsearch"

    except Exception as exc:
        try:
            self.retry(exc=exc, countdown=10)
        except self.MaxRetriesExceededError:
            return f"Failed after retries for vehicle user {vehicle_user_id}: {exc}"


@shared_task(bind=True, max_retries=3)
def delete_vehicle_user_from_elasticsearch(self, vehicle_user_id):
    try:
        ELASTIC_CLIENT.delete(index="vehicle_users", id=vehicle_user_id, ignore=[404])
        return f"Vehicle user {vehicle_user_id} deleted successfully"

    except Exception as exc:
        try:
            self.retry(exc=exc, countdown=10)
        except self.MaxRetriesExceededError:
            return f"Failed to delete vehicle user {vehicle_user_id}: {exc}"

@shared_task(bind=True, max_retries=3)
def delete_index_from_elasticsearch(self, index_name):
    try:
        ELASTIC_CLIENT.indices.delete(index=index_name, ignore=[404])
        return f"Index {index_name} deleted successfully"
    except Exception as exc:
        try:
            self.retry(exc=exc, countdown=10)
        except self.MaxRetriesExceededError:
            return f"Failed to delete index {index_name}: {exc}"
