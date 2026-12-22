import logging
from urllib.parse import urlsplit

import requests
from django.core.cache import cache
from django.http import HttpResponse  # pyright: ignore[reportMissingModuleSource]
from django.shortcuts import get_object_or_404, redirect, render
from .models import AppliedJob, Customer, JobNotification, SavedJob

ARBEITNOW_API_URL = 'https://www.arbeitnow.com/api/job-board-api'
ARBEITNOW_CACHE_KEY = 'arbeitnow_jobs_page_1'
logger = logging.getLogger(__name__)

class ArbeitnowAPIError(Exception):
    pass

def get_arbeitnow_jobs():
    """Fetch and cache one page of public job listings."""
    cached_jobs = cache.get(ARBEITNOW_CACHE_KEY)
    if cached_jobs is not None:
        return cached_jobs
    try:
        response = requests.get(ARBEITNOW_API_URL, params={'page': 1}, timeout=5)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        logger.exception("Unable to fetch jobs from Arbeitnow")
        raise ArbeitnowAPIError(
            "Unable to load jobs from Arbeitnow right now."
        ) from exc
    if not isinstance(payload, dict) or not isinstance(payload.get('data'), list):
        logger.error("Arbeitnow returned an unexpected response format")
        raise ArbeitnowAPIError("Arbeitnow returned an unexpected response.")
    jobs = payload['data']
    if not all(isinstance(job, dict) for job in jobs):
        logger.error("Arbeitnow returned a job with an unexpected format")
        raise ArbeitnowAPIError("Arbeitnow returned an unexpected response.")

    cache.set(ARBEITNOW_CACHE_KEY, jobs, 900)
    return jobs


def _jobseeker_home(request, username):
    try:
        jobs = get_arbeitnow_jobs()
        arbeitnow_error = ""
    except ArbeitnowAPIError as exc:
        jobs = []
        arbeitnow_error = str(exc)

    arbeitnow_jobs = []
    for job in jobs:
        job = job.copy()
        apply_url = job.get("url", "")
        if not isinstance(apply_url, str):
            apply_url = ""
        try:
            parsed_url = urlsplit(apply_url)
        except ValueError:
            apply_url = ""
        else:
            if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
                apply_url = ""
        job["url"] = apply_url
        arbeitnow_jobs.append(job)

    return render(request, 'delivery/jobseeker_home.html', {
        "job": JobNotification.objects.all(),
        "username": username,
        "chatbot_role": "USER",
        "chatbot_username": username,
        "arbeitnow_jobs": arbeitnow_jobs,
        "arbeitnow_error": arbeitnow_error,
    })


# Create your views here.
def index(request):
    return render(request, 'delivery/index.html')

def open_signup(request):
    return render(request, 'delivery/signup.html')

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        address = request.POST.get('address')
        try:
            Customer.objects.get(username = username)
            return HttpResponse("Duplicate username!")
        except:
            Customer.objects.create(
                username = username,
                password = password,
                email = email,
                mobile = mobile,
                address = address,
            )
    return render(request, 'delivery/signin.html')

def open_signin(request):
    return render(request, 'delivery/signin.html')

def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            customer = Customer.objects.get(
                username=username,
                password=password,
            )
        except Customer.DoesNotExist:
            return HttpResponse("Please signup before signin")

        request.session.cycle_key()
        request.session["customer_id"] = customer.id
        request.session["username"] = customer.username
        if username.lower() == 'admin':
            request.session["role"] = "ADMIN"
            return render(request, 'delivery/admin_home.html', {
                "chatbot_role": "ADMIN",
                "chatbot_username": customer.username,
            })

        request.session["role"] = "USER"
        return _jobseeker_home(request, username)

def signout(request):
    request.session.flush()
    return redirect('open_signin')

def open_add_job(request):
    return render(request, 'delivery/add_job.html')

def add_job(request):
    if request.method == 'POST':
        job_title = request.POST.get('job_title')
        company_name = request.POST.get('company_name')
        job_description = request.POST.get('job_description')
        job_role = request.POST.get('job_role')
        required_skills = request.POST.get('required_skills')
        experience_required = request.POST.get('experience_required')
        job_location = request.POST.get('job_location')
        employment_type = request.POST.get('employment_type')
        salary_package = request.POST.get('salary_package')
        number_of_openings = request.POST.get('number_of_openings')
        application_deadline = request.POST.get('application_deadline')
        apply_link = request.POST.get('apply_link')

        try:
            JobNotification.objects.get(company_name=company_name)
            return HttpResponse("Duplicate company name!")
        except JobNotification.DoesNotExist:
            # Create a new JobNotification instance
            job_notification = JobNotification.objects.create(
                job_title=job_title,
                company_name=company_name,
                job_description=job_description,
                job_role=job_role,
                required_skills=required_skills,
                experience_required=experience_required,
                job_location=job_location,
                employment_type=employment_type,
                salary_package=salary_package,
                number_of_openings=number_of_openings,
                application_deadline=application_deadline,
                apply_link=apply_link
            )
        return HttpResponse("Job notification added successfully!")
    return render(request, 'delivery/admin_home.html')

def admin_home(request):
    return render(request, 'delivery/admin_home.html', {
        "chatbot_role": "ADMIN",
        "chatbot_username": request.session.get("username", "admin"),
    })

def show_job(request):
    jobs = JobNotification.objects.all()
    return render(request, 
                  'delivery/show_job.html', {
        'jobList': jobs
    })

def open_update_job(request, job_id):
    try:
        job = JobNotification.objects.get(id=job_id)
        return render(request,
         'delivery/update_job.html', {'job': job})
    except JobNotification.DoesNotExist:
        return HttpResponse("Job not found.")

def update_job(request, job_id):
    try:
        job = JobNotification.objects.get(id=job_id)
        if request.method == 'POST':
            job.job_title = request.POST.get('job_title')
            job.company_name = request.POST.get('company_name')
            job.job_description = request.POST.get('job_description')
            job.job_role = request.POST.get('job_role')
            job.required_skills = request.POST.get('required_skills')
            job.experience_required = request.POST.get('experience_required')
            job.job_location = request.POST.get('job_location')
            job.employment_type = request.POST.get('employment_type')
            job.salary_package = request.POST.get('salary_package')
            job.number_of_openings = request.POST.get('number_of_openings')
            job.application_deadline = request.POST.get('application_deadline')
            job.apply_link = request.POST.get('apply_link')

            # Save the updated job notification
            job.save()
            return render(request, 'delivery/show_job.html', {'job': job})
    except JobNotification.DoesNotExist:
        return HttpResponse("Job not found.")

def delete_job(request, job_id):
    try:
        job = JobNotification.objects.get(id=job_id)
        job.delete()
        return redirect('show_job')
    except JobNotification.DoesNotExist:
        return HttpResponse("Job not found.")

def job_seeker_home(request, username):
    return _jobseeker_home(request, username)

def job_details(request, job_id, username):
    job = get_object_or_404(JobNotification, id=job_id)
    return render(request, 'delivery/view_details.html',
                   {'job': job, 'username': username})

def save_job(request, job_id, username):
    customer = get_object_or_404(
        Customer,
        username=username
    )
    job = get_object_or_404(
        JobNotification,
        id=job_id
    )
    SavedJob.objects.get_or_create(
        customer=customer,
        job=job
    )
    return redirect('saved_jobs', username=username)

def saved_jobs(request, username):
    customer = get_object_or_404(Customer, username=username)
    saved_entries = customer.saved_jobs.all()
    return render(request, 'delivery/saved_jobs.html',
                   {'saved_entries': saved_entries, 'username': username})

def remove_saved_job(request, saved_id, username):
    saved_job = get_object_or_404(SavedJob, id=saved_id)
    saved_job.delete()
    return redirect('saved_jobs', username=username)

def apply_job(request, job_id, username):
    customer = get_object_or_404(Customer, username=username)
    job = get_object_or_404(JobNotification, id=job_id)

    if AppliedJob.objects.filter(customer=customer, job=job).exists():
        return HttpResponse("You have already applied for this job.")

    AppliedJob.objects.create(customer=customer, job=job)

    return redirect('job_seeker_home', username=username)

def application_history(request, username):
    customer = get_object_or_404(Customer, username=username)
    applied_jobs = customer.applied_jobs.select_related('customer', 'job')
    return render(request, 'delivery/applications.html',
                  {'applied_jobs': applied_jobs, 'username': username})

def show_applications(request):
    applied_jobs = AppliedJob.objects.select_related('customer', 'job').order_by('-applied_at')
    return render(request, 'delivery/applications.html', {
        'applied_jobs': applied_jobs,
        'is_admin_view': True,
    })

def show_application(request, application_id, username):
    application = get_object_or_404(
        AppliedJob.objects.select_related('customer', 'job'),
        id=application_id,
        customer__username=username,
    )
    return render(request, 'delivery/applications.html', {
        'applied_jobs': [application],
        'username': username,
    })