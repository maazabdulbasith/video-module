from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404

from .models import InterviewSession
from .serializers import (
    InterviewSessionCreateSerializer,
    InterviewSessionDetailSerializer,
)


class InterviewSessionViewSet(viewsets.ModelViewSet):
    queryset = InterviewSession.objects.all().order_by('-created_at')
    http_method_names = ["post", "get"]

    def get_serializer_class(self):
        if self.action == 'create':
            return InterviewSessionCreateSerializer
        return InterviewSessionDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        session = InterviewSession.objects.create(status='pending')
        session.video = serializer.validated_data['video']
        session.save()

        # defer import to avoid circular
        from .tasks import analyze_interview_video
        analyze_interview_video.delay(session.id)

        detail = InterviewSessionDetailSerializer(session)
        headers = self.get_success_headers(detail.data)
        return Response(detail.data, status=status.HTTP_201_CREATED, headers=headers)

    def retrieve(self, request, pk=None):
        session = get_object_or_404(InterviewSession, pk=pk)
        data = InterviewSessionDetailSerializer(session).data
        return Response(data)


