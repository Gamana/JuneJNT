from django.db import models

# Create your models here.
class Customer(models.Model):
    username = models.CharField(max_length = 20)
    password = models.CharField(max_length = 20)
    email = models.CharField(max_length = 20)
    mobile = models.CharField(max_length = 10)
    address = models.CharField(max_length = 50)

class JobNotification(models.Model):
    EMPLOYMENT_TYPES = (
        ('Full-Time', 'Full-Time'),
        ('Part-Time', 'Part-Time'),
        ('Internship', 'Internship'),
    )
    STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Closed', 'Closed'),
    )
    job_title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    job_description = models.TextField()
    job_role = models.CharField(max_length=150)
    required_skills = models.CharField(max_length=300)
    experience_required = models.CharField(max_length=100)
    job_location = models.CharField(max_length=150)
    employment_type = models.CharField(max_length=50, choices=EMPLOYMENT_TYPES, default='Full-Time')
    salary_package = models.CharField(max_length=100)
    number_of_openings = models.PositiveIntegerField(default=1)
    application_deadline = models.DateField(null=True, blank=True)
    apply_link = models.URLField(max_length=500, blank=True, default='')
    posted_date = models.DateTimeField(auto_now_add=True)
    job_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    company_logo = models.URLField(max_length=500, blank=True, default='https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=400&q=80')
    posted_by = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name='posted_jobs')
# Model alias
Job = JobNotification


class SavedJob(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='saved_jobs'
    )

    job = models.ForeignKey(
        JobNotification,
        on_delete=models.CASCADE
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.username} saved {self.job.job_title}"

class AppliedJob(models.Model):
    STATUS_CHOICES = (
        ('Submitted', 'Submitted'),
        ('Under Review', 'Under Review'),
        ('Shortlisted', 'Shortlisted'),
        ('Rejected', 'Rejected'),
        ('Hired', 'Hired'),
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='applied_jobs'
    )

    job = models.ForeignKey(
        JobNotification,
        on_delete=models.CASCADE
    )

    applied_at = models.DateTimeField(auto_now_add=True)
    application_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Under Review',
    )

    def __str__(self):
        return f"{self.customer.username} applied for {self.job.job_title}"
