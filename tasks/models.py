from django.db import models
from django.contrib.auth import get_user_model
import uuid


User = get_user_model()


class APIToken(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='api_tokens')
    key = models.CharField(max_length=64, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = uuid.uuid4().hex
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Token for {self.user.username}"


class Task(models.Model):
    STATUS_TODO = 'todo'
    STATUS_DONE = 'done'
    STATUS_CHOICES = [
        (STATUS_TODO, 'Not done'),
        (STATUS_DONE, 'Done'),
    ]

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=16, choices=STATUS_CHOICES, default=STATUS_TODO)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
