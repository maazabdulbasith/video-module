from celery import shared_task
from django.db import transaction
from .models import InterviewSession
from .processing import analyze_video_visual


@shared_task
def analyze_interview_video(session_id: int):
    try:
        session = InterviewSession.objects.get(id=session_id)
    except InterviewSession.DoesNotExist:
        return

    try:
        with transaction.atomic():
            session.status = 'processing'
            session.save(update_fields=['status'])

        result = analyze_video_visual(session.video.path)

        with transaction.atomic():
            session.result = result
            session.status = 'completed'
            session.error_message = None
            session.save(update_fields=['result', 'status', 'error_message'])
    except Exception as exc:
        with transaction.atomic():
            session.status = 'failed'
            session.error_message = str(exc)
            session.save(update_fields=['status', 'error_message'])


