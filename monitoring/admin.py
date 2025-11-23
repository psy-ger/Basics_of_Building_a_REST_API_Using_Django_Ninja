from django.contrib import admin
from .models import Server, Metric, Alert


@admin.register(Server)
class ServerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'host', 'is_online', 'owner', 'created_at')
    search_fields = ('name', 'host', 'owner__username')


@admin.register(Metric)
class MetricAdmin(admin.ModelAdmin):
    list_display = ('id', 'server', 'name', 'value', 'created_at')
    search_fields = ('server__name', 'name')


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('id', 'server', 'metric_name', 'value',
                    'threshold', 'acknowledged', 'created_at')
    list_filter = ('acknowledged',)
