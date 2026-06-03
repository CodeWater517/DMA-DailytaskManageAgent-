from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.goals.models import LongTermGoal, MidTermGoal


class GoalApiTests(APITestCase):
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
        self.client.force_authenticate(self.user)

    def test_long_term_goal_crud_uses_camel_case_response(self):
        LongTermGoal.objects.create(user=self.other_user, title="Other private goal")

        create_response = self.client.post(
            "/api/v1/goals/long-term",
            {
                "title": "Build daily planning habit",
                "description": "Keep goals and tasks connected",
                "status": "ACTIVE",
            },
            format="json",
        )

        self.assertEqual(create_response.status_code, 200)
        goal_id = create_response.data["data"]["id"]
        self.assertEqual(create_response.data["data"]["title"], "Build daily planning habit")
        self.assertIn("createdAt", create_response.data["data"])
        self.assertIn("updatedAt", create_response.data["data"])

        list_response = self.client.get("/api/v1/goals/long-term")

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(len(list_response.data["data"]), 1)
        self.assertEqual(list_response.data["data"][0]["id"], goal_id)

        update_response = self.client.put(
            f"/api/v1/goals/long-term/{goal_id}",
            {"title": "Updated habit", "description": "", "status": "ARCHIVED"},
            format="json",
        )

        self.assertEqual(update_response.status_code, 200)
        self.assertIsNone(update_response.data["data"]["description"])
        self.assertEqual(update_response.data["data"]["status"], "ARCHIVED")

        delete_response = self.client.delete(f"/api/v1/goals/long-term/{goal_id}")

        self.assertEqual(delete_response.status_code, 200)
        self.assertEqual(delete_response.data["message"], "deleted")

    def test_mid_term_goal_validates_long_term_goal_owner_and_date_range(self):
        own_long_goal = LongTermGoal.objects.create(user=self.user, title="Own long goal")
        other_long_goal = LongTermGoal.objects.create(user=self.other_user, title="Other long goal")

        invalid_owner_response = self.client.post(
            "/api/v1/goals/mid-term",
            {
                "longTermGoalId": other_long_goal.id,
                "title": "Invalid owner",
                "status": "ACTIVE",
            },
            format="json",
        )

        self.assertEqual(invalid_owner_response.status_code, 400)

        invalid_dates_response = self.client.post(
            "/api/v1/goals/mid-term",
            {
                "longTermGoalId": own_long_goal.id,
                "title": "Invalid dates",
                "status": "ACTIVE",
                "startDate": "2026-06-10",
                "targetDate": "2026-06-03",
            },
            format="json",
        )

        self.assertEqual(invalid_dates_response.status_code, 400)

        valid_response = self.client.post(
            "/api/v1/goals/mid-term",
            {
                "longTermGoalId": own_long_goal.id,
                "title": "Ship Django backend",
                "description": "",
                "status": "ACTIVE",
                "startDate": "2026-06-03",
                "targetDate": "2026-06-30",
            },
            format="json",
        )

        self.assertEqual(valid_response.status_code, 200)
        self.assertEqual(valid_response.data["data"]["longTermGoalId"], own_long_goal.id)
        self.assertIsNone(valid_response.data["data"]["description"])
        self.assertEqual(MidTermGoal.objects.filter(user=self.user).count(), 1)
