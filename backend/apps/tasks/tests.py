from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.goals.models import MidTermGoal
from apps.tasks.models import DailyTask


class TaskApiTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            email="owner@example.com",
            password="secret123",
            display_name="Owner",
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="secret123",
            display_name="Other",
        )
        self.goal = MidTermGoal.objects.create(user=self.user, title="Own mid goal")
        self.other_goal = MidTermGoal.objects.create(user=self.other_user, title="Other mid goal")
        self.client.force_authenticate(self.user)

    def test_task_crud_completion_and_summary_are_user_scoped(self):
        DailyTask.objects.create(
            user=self.other_user,
            task_date="2026-06-03",
            title="Other private task",
        )

        create_response = self.client.post(
            "/api/v1/tasks",
            {
                "midTermGoalId": self.goal.id,
                "taskDate": "2026-06-03",
                "title": "Write Django tests",
                "description": "",
                "priority": "HIGH",
            },
            format="json",
        )

        self.assertEqual(create_response.status_code, 200)
        task_id = create_response.data["data"]["id"]
        self.assertEqual(create_response.data["data"]["midTermGoalId"], self.goal.id)
        self.assertEqual(create_response.data["data"]["taskDate"], "2026-06-03")
        self.assertIsNone(create_response.data["data"]["description"])
        self.assertFalse(create_response.data["data"]["completed"])

        list_response = self.client.get("/api/v1/tasks", {"date": "2026-06-03"})

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(len(list_response.data["data"]), 1)
        self.assertEqual(list_response.data["data"][0]["id"], task_id)

        completion_response = self.client.patch(
            f"/api/v1/tasks/{task_id}/completion",
            {"completed": True},
            format="json",
        )

        self.assertEqual(completion_response.status_code, 200)
        self.assertTrue(completion_response.data["data"]["completed"])
        self.assertIsNotNone(completion_response.data["data"]["completedAt"])

        summary_response = self.client.get(
            "/api/v1/tasks/summary",
            {"startDate": "2026-06-03", "endDate": "2026-06-04"},
        )

        self.assertEqual(summary_response.status_code, 200)
        self.assertEqual(summary_response.data["data"][0]["date"], "2026-06-03")
        self.assertEqual(summary_response.data["data"][0]["totalTasks"], 1)
        self.assertEqual(summary_response.data["data"][0]["completedTasks"], 1)
        self.assertEqual(summary_response.data["data"][0]["completionRate"], 1.0)
        self.assertEqual(summary_response.data["data"][1]["totalTasks"], 0)

    def test_task_rejects_mid_term_goal_from_another_user(self):
        response = self.client.post(
            "/api/v1/tasks",
            {
                "midTermGoalId": self.other_goal.id,
                "taskDate": "2026-06-03",
                "title": "Invalid owner",
                "priority": "MEDIUM",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_summary_rejects_invalid_date_range(self):
        response = self.client.get(
            "/api/v1/tasks/summary",
            {"startDate": "2026-06-04", "endDate": "2026-06-03"},
        )

        self.assertEqual(response.status_code, 400)
