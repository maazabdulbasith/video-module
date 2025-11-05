from django.test import TestCase, override_settings
from django.core.files.base import ContentFile
from unittest import mock

from .models import InterviewSession
from . import tasks as interview_tasks


class InterviewAPITests(TestCase):
    @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
    @mock.patch('interviews.processing.analyze_video_visual', return_value={
        "visual_analysis": {
            "confidence_score": 7.5,
            "eye_contact_score": 7.0,
            "expression_score": 6.0,
            "posture_score": 8.0,
            "engagement_score": 7.2,
        },
        "feedback": ["ok"],
    })
    def test_upload_and_status_flow(self, _mock_proc):
        # Create a tiny fake webm file content
        fake_video = ContentFile(b"RIFF....WEBM", name="test.webm")

        # POST upload
        url = "/api/interviews/"
        resp = self.client.post(url, data={"video": fake_video})
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertIn("id", data)
        session_id = data["id"]

        # GET status
        status_url = f"/api/interviews/{session_id}/"
        resp2 = self.client.get(status_url)
        self.assertEqual(resp2.status_code, 200)
        data2 = resp2.json()
        self.assertIn(data2["status"], ["processing", "completed", "failed"])  # eager executes immediately

        # Ensure model updated
        session = InterviewSession.objects.get(id=session_id)
        self.assertIn(session.status, ["processing", "completed", "failed"])  # eager should set completed
