from django.db import models


def upload_video_path(instance, filename):
    return f"videos/{instance.id or 'new'}/{filename}"


class InterviewSession(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    video = models.FileField(upload_to=upload_video_path, null=True, blank=True)
    result = models.JSONField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)

    def __str__(self) -> str:
        return f"InterviewSession {self.id} ({self.status})"


