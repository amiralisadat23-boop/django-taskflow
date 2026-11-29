from unittest.mock import patch
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Job

class JobAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch("apps.jobs.views.execute_job.delay")
    def test_create_job_queues_task(self, delay):
        response = self.client.post(
            "/api/jobs/",
            {"task_type": "demo.echo", "payload": {"message": "hello"}},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], Job.Status.QUEUED)
        self.assertEqual(Job.objects.count(), 1)
        delay.assert_called_once()

    def test_reject_unsupported_task_type(self):
        response = self.client.post(
            "/api/jobs/", {"task_type": "arbitrary.python", "payload": {}}, format="json"
        )
        self.assertEqual(response.status_code, 400)

    def test_list_jobs(self):
        Job.objects.create(task_type="demo.echo")
        response = self.client.get("/api/jobs/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
