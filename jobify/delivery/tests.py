from unittest.mock import Mock, patch

import requests
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import AppliedJob, Customer, JobNotification, SavedJob


class ArbeitnowJobsTests(TestCase):
    def setUp(self):
        cache.delete("arbeitnow_jobs_page_1")

    @patch("delivery.views.requests.get")
    def test_job_seeker_dashboard_displays_arbeitnow_jobs(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            "data": [{
                "title": "Python Developer",
                "company_name": "Example Co",
                "location": "Remote",
                "job_types": ["Full-time"],
                "tags": ["Python", "Django"],
                "remote": True,
                "url": "https://www.arbeitnow.com/jobs/example",
            }],
        }
        mock_get.return_value = mock_response

        response = self.client.get(
            reverse("job_seeker_home", args=["candidate"])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Developer")
        self.assertContains(response, "Example Co")
        self.assertContains(
            response,
            'href="https://www.arbeitnow.com/jobs/example"',
        )
        mock_get.assert_called_once_with(
            "https://www.arbeitnow.com/api/job-board-api",
            params={"page": 1},
            timeout=5,
        )
        mock_response.raise_for_status.assert_called_once_with()

    @patch("delivery.views.requests.get", side_effect=requests.Timeout)
    def test_job_seeker_dashboard_reports_arbeitnow_unavailable(self, mock_get):
        response = self.client.get(
            reverse("job_seeker_home", args=["candidate"])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Unable to load jobs from Arbeitnow right now.",
        )

    @patch("delivery.views.requests.get")
    def test_dashboard_uses_cached_arbeitnow_jobs(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            "data": [{
                "title": "Cached Developer",
                "company_name": "Example Co",
                "url": "https://www.arbeitnow.com/jobs/cached",
            }],
        }
        mock_get.return_value = mock_response

        dashboard_url = reverse("job_seeker_home", args=["candidate"])
        first_response = self.client.get(dashboard_url)
        second_response = self.client.get(dashboard_url)

        self.assertEqual(first_response.status_code, 200)
        self.assertContains(second_response, "Cached Developer")
        mock_get.assert_called_once()

    @patch("delivery.views.requests.get")
    def test_job_with_non_http_apply_url_is_not_linked(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            "data": [{
                "title": "Unsafe link job",
                "url": "javascript:alert(1)",
            }],
            "links": {},
        }
        mock_get.return_value = mock_response

        response = self.client.get(
            reverse("job_seeker_home", args=["candidate"])
        )

        self.assertContains(response, "Apply link unavailable")
        self.assertNotContains(response, 'href="javascript:alert(1)"')


class CandidateApplicationsTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            username="candidate",
            password="password",
            email="candidate@example.com",
            mobile="1234567890",
            address="Example Street",
        )
        self.job = JobNotification.objects.create(
            job_title="Developer",
            company_name="Example Company",
            job_description="Build software.",
            job_role="Software Developer",
            required_skills="Python",
            experience_required="Entry-level",
            job_location="Remote",
            salary_package="Competitive",
        )

    def test_application_is_stored_and_visible_to_admin(self):
        response = self.client.get(
            reverse("apply_job", args=[self.job.id, self.customer.username])
        )

        self.assertRedirects(
            response,
            reverse("job_seeker_home", args=[self.customer.username]),
        )
        self.assertEqual(AppliedJob.objects.count(), 1)
        self.assertEqual(SavedJob.objects.count(), 0)

        admin_response = self.client.get(reverse("show_applications"))
        self.assertEqual(admin_response.status_code, 200)
        self.assertContains(admin_response, self.customer.username)
        self.assertContains(admin_response, self.customer.email)
        self.assertContains(admin_response, self.job.job_title)
        self.assertContains(admin_response, self.job.company_name)

    def test_applying_twice_does_not_create_duplicate_applications(self):
        apply_url = reverse("apply_job", args=[self.job.id, self.customer.username])

        self.client.get(apply_url)
        response = self.client.get(apply_url)

        self.assertContains(response, "You have already applied for this job.")
        self.assertEqual(AppliedJob.objects.count(), 1)
