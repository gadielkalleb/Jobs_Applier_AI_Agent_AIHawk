from apps.api.services.aihawk.job import Job
from apps.api.services.aihawk.job_application import JobApplication


from dataclasses import dataclass

@dataclass
class JobContext:
    job: Job = None
    job_application: JobApplication = None