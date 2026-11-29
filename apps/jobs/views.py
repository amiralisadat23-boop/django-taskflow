from django.db import transaction
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Job
from .serializers import JobSerializer
from .tasks import execute_job

class JobListCreateView(generics.ListCreateAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer

    def perform_create(self, serializer):
        job = serializer.save()
        transaction.on_commit(lambda: execute_job.delay(str(job.id)))

class JobDetailView(generics.RetrieveAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    lookup_field = "id"

class JobRetryView(APIView):
    def post(self, request, id):
        try:
            job = Job.objects.get(id=id)
        except Job.DoesNotExist:
            return Response({"detail": "Job not found."}, status=404)
        if job.status != Job.Status.FAILED:
            return Response({"detail": "Only failed jobs can be retried."}, status=400)
        job.status = Job.Status.QUEUED
        job.attempts = 0
        job.error = ""
        job.result = None
        job.finished_at = None
        job.save()
        transaction.on_commit(lambda: execute_job.delay(str(job.id)))
        return Response(JobSerializer(job).data, status=202)
