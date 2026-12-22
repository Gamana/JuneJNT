from datetime import date

from django.db.models import Count, Q

from ..models import AppliedJob, JobNotification


class JobDatabase:
    def admin_stats(self):
        total = JobNotification.objects.count()
        active = JobNotification.objects.filter(job_status="Active").count()
        inactive = total - active
        top_jobs = list(
            JobNotification.objects.annotate(
                applicant_count=Count("appliedjob")
            ).order_by("-applicant_count", "job_title").values(
                "job_title",
                "company_name",
                "applicant_count",
            )[:5]
        )
        return {
            "total_jobs": total,
            "active_jobs": active,
            "inactive_jobs": inactive,
            "top_jobs": top_jobs,
        }

    def admin_application_count(self, query):
        matches = list(
            JobNotification.objects.filter(
                Q(job_title__icontains=query) | Q(job_role__icontains=query)
            ).annotate(
                applicant_count=Count("appliedjob")
            ).order_by("-applicant_count", "job_title").values(
                "job_title",
                "company_name",
                "applicant_count",
            )[:5]
        )
        return {"query": query, "matches": matches}

    def search_jobs(self, query="", status="Active", fresher=False, limit=10):
        queryset = JobNotification.objects.all()
        if status:
            queryset = queryset.filter(job_status=status)
        if status == "Active":
            queryset = queryset.filter(
                Q(application_deadline__gte=date.today())
                | Q(application_deadline__isnull=True)
            )
        if query:
            queryset = queryset.filter(
                Q(job_title__icontains=query)
                | Q(company_name__icontains=query)
                | Q(job_role__icontains=query)
                | Q(required_skills__icontains=query)
                | Q(job_location__icontains=query)
                | Q(job_description__icontains=query)
            )
        if fresher:
            queryset = queryset.filter(
                Q(experience_required__icontains="fresher")
                | Q(experience_required__icontains="entry")
                | Q(experience_required__regex=r"(^|[^0-9])0([^0-9]|$)")
                | Q(experience_required__icontains="not specified")
            )
        return list(
            queryset.order_by("-posted_date").values(
                "id",
                "job_title",
                "company_name",
                "job_role",
                "required_skills",
                "experience_required",
                "job_location",
                "employment_type",
                "salary_package",
                "application_deadline",
                "job_status",
            )[:limit]
        )

    def application_status(self, customer):
        applications = AppliedJob.objects.filter(
            customer=customer
        ).select_related("job").order_by("-applied_at")
        return [
            {
                "job_title": application.job.job_title,
                "company_name": application.job.company_name,
                "status": application.application_status,
                "applied_at": application.applied_at.isoformat(),
            }
            for application in applications
        ]
