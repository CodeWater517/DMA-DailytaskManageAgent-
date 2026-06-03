from unittest.mock import patch

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.goals.models import LongTermGoal, MidTermGoal
from apps.tasks.models import DailyTask


class PlannerApiTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            email="planner@example.com",
            password="secret123",
            display_name="Planner",
        )
        self.client.force_authenticate(self.user)

    @patch("apps.planner.services.OpenAIPlannerClient.generate")
    def test_suggestions_use_openai_client_when_available(self, mock_generate):
        mock_generate.return_value = {
            "summary": "AI summary",
            "suggestions": [
                {
                    "midTermGoalId": None,
                    "title": "AI generated task",
                    "description": "Use external planning context",
                    "priority": "HIGH",
                }
            ],
        }

        response = self.client.post(
            "/api/v1/planner/suggestions",
            {"planDate": "2026-06-03"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["summary"], "AI summary")
        self.assertEqual(response.data["data"]["suggestions"][0]["title"], "AI generated task")
        mock_generate.assert_called_once()

    @patch("apps.planner.services.OpenAIPlannerClient.generate")
    def test_suggestions_fall_back_to_rule_agent_when_openai_fails(self, mock_generate):
        mock_generate.side_effect = RuntimeError("external API unavailable")
        LongTermGoal.objects.create(user=self.user, title="Long goal")
        mid_goal = MidTermGoal.objects.create(
            user=self.user,
            title="Ship v1",
            target_date="2026-06-10",
        )
        DailyTask.objects.create(
            user=self.user,
            mid_term_goal=mid_goal,
            task_date="2026-06-02",
            title="Finish previous task",
            completed=False,
        )

        response = self.client.post(
            "/api/v1/planner/suggestions",
            {"planDate": "2026-06-03"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("最近 7 天", response.data["data"]["summary"])
        self.assertEqual(response.data["data"]["suggestions"][0]["priority"], "HIGH")
        self.assertIn("继续完成", response.data["data"]["suggestions"][0]["title"])

    def test_adopt_suggestions_creates_daily_tasks(self):
        mid_goal = MidTermGoal.objects.create(user=self.user, title="Ship v1")

        response = self.client.post(
            "/api/v1/planner/suggestions/adopt",
            {
                "planDate": "2026-06-03",
                "suggestions": [
                    {
                        "midTermGoalId": mid_goal.id,
                        "title": "Adopt this task",
                        "description": "",
                        "priority": "MEDIUM",
                    }
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"][0]["title"], "Adopt this task")
        self.assertIsNone(response.data["data"][0]["description"])
        self.assertEqual(DailyTask.objects.filter(user=self.user).count(), 1)
