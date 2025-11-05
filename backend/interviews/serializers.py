from rest_framework import serializers
from .models import InterviewSession


class InterviewSessionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewSession
        fields = ["id", "video"]
        extra_kwargs = {"video": {"write_only": True}}


class InterviewSessionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewSession
        fields = [
            "id",
            "status",
            "result",
            "error_message",
            "created_at",
            "updated_at",
        ]


