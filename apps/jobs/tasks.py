from celery import shared_task
from django.utils import timezone
from .models import Job

@shared_task(bind=True, max_retries=3, name="apps.jobs.execute_job")
def execute_job(self, job_id):
    try:
        job = Job.objects.get(id=job_id)
    except Job.DoesNotExist:
        return

    job.status = Job.Status.RUNNING
    job.attempts += 1
    job.started_at = job.started_at or timezone.now()
    job.error = ""
    job.save(update_fields=["status", "attempts", "started_at", "error", "updated_at"])

    try:
        if job.task_type == "demo.echo":
            result = {"echo": job.payload}
        elif job.task_type == "demo.fail_once":
            if job.attempts == 1:
                raise RuntimeError("Demo transient failure. The retry should succeed.")
            result = {"message": "Recovered after retry", "attempt": job.attempts}
        else:
            raise ValueError(f"Unknown task type: {job.task_type}")

        job.status = Job.Status.SUCCEEDED
        job.result = result
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "result", "finished_at", "updated_at"])
        return result
    except Exception as exc:
        job.error = str(exc)
        if job.attempts <= job.max_retries:
            job.status = Job.Status.QUEUED
            job.save(update_fields=["status", "error", "updated_at"])
            raise self.retry(exc=exc, countdown=min(2 ** job.attempts, 60), max_retries=job.max_retries)
        job.status = Job.Status.FAILED
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error", "finished_at", "updated_at"])
        raise
