from django.contrib import admin
from .models import Vehicle_User
from .tasks import sync_vehicle_user_to_elasticsearch, delete_vehicle_user_from_elasticsearch, delete_index_from_elasticsearch
from django.utils.html import format_html
from django.http import HttpResponse
import csv
from datetime import datetime
from core.settings import ELASTIC_CLIENT
# Register your models here.
@admin.register(Vehicle_User)
class Vehicle_User_Admin(admin.ModelAdmin):
    list_display = ('name', 'email', 'mobile_number', 'vehicle_number', 'created_at', 'sync_status')
    search_fields = ('name', 'email', 'mobile_number', 'vehicle_number')
    readonly_fields = ('created_at', 'sync_status')
    list_filter = ('created_at',)

    actions = ('sync_to_elasticsearch', 'delete_from_elasticsearch', 'delete_index_from_elasticsearch', 'export_as_csv')

    def sync_to_elasticsearch(self, request, queryset):
        for vehicle_user in queryset:
            sync_vehicle_user_to_elasticsearch.delay(vehicle_user.id)
        self.message_user(request, f"Triggered sync for {queryset.count()} vehicle users")

    sync_to_elasticsearch.short_description = "Sync selected vehicle users to Elasticsearch"

    def delete_from_elasticsearch(self, request, queryset):
        for vehicle_user in queryset:
            delete_vehicle_user_from_elasticsearch.delay(vehicle_user.id)
        self.message_user(request, f"Triggered delete for {queryset.count()} vehicle users")

    delete_from_elasticsearch.short_description = "Delete selected vehicle users from Elasticsearch"
    
    
    def export_as_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="vehicle_users_{}.csv"'.format(datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))    
        writer = csv.writer(response)
        writer.writerow(['Name', 'Email', 'Mobile Number', 'Vehicle Number', 'Created At'])
        for vehicle_user in queryset:
            writer.writerow([vehicle_user.name, vehicle_user.email, vehicle_user.mobile_number, vehicle_user.vehicle_number, vehicle_user.created_at])
        return response
    export_as_csv.short_description = "Export selected vehicle users as CSV"

    def delete_index_from_elasticsearch(self, request, queryset):
        delete_index_from_elasticsearch.delay("vehicle_users")
        self.message_user(request, f"Triggered delete index from Elasticsearch successfully")

    delete_index_from_elasticsearch.short_description = "Delete index from Elasticsearch"

    @admin.display(description="Sync Status")
    def sync_status(self, obj):

        try:
            exists = ELASTIC_CLIENT.exists(index="vehicle_users", id=obj.id)
            if exists:
                return format_html('<span style="color: green;">Synced</span>')
            else:
                return format_html('<span style="color: red;">Not Synced</span>')
        except:
            return format_html('<span style="color: orange;">Error</span>')