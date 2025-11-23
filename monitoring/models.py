from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Server(models.Model):
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='servers')
    name = models.CharField(max_length=200)
    host = models.CharField(max_length=200)
    is_online = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.host})"


class Metric(models.Model):
    server = models.ForeignKey(
        Server, on_delete=models.CASCADE, related_name='metrics')
    name = models.CharField(max_length=100)
    value = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name}={self.value} on {self.server.name}"


class Alert(models.Model):
    server = models.ForeignKey(
        Server, on_delete=models.CASCADE, related_name='alerts')
    metric_name = models.CharField(max_length=100)
    value = models.FloatField()
    threshold = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Alert {self.metric_name}={self.value} (threshold {self.threshold}) on {self.server.name}"
