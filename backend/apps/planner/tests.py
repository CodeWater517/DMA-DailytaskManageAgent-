import json
from datetime import date
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APITestCase

from apps.goals.models import LongTermGoal, MidTermGoal
from apps.habits.models import Habit, HabitCheckin
from apps.planner.services import OpenAIPlannerClient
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

    @patch("apps.planner.services.OpenAIPlannerClient.generate")
    def test_suggestions_include_habit_context_for_openai(self, mock_generate):
        mock_generate.return_value = {
            "summary": "AI summary with habits",
            "suggestions": [
                {
                    "midTermGoalId": None,
                    "title": "补上读论文打卡",
                    "description": "保持固定任务连续性",
                    "priority": "HIGH",
                }
            ],
        }
        habit = Habit.objects.create(user=self.user, title="读论文")
        HabitCheckin.objects.create(
            user=self.user,
            habit=habit,
            date="2026-06-02",
            completed=True,
        )

        response = self.client.post(
            "/api/v1/planner/suggestions",
            {"planDate": "2026-06-03"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        habit_context = mock_generate.call_args.args[4]
        self.assertEqual(habit_context["todayHabits"][0]["title"], "读论文")
        self.assertEqual(habit_context["recentCheckins"][0]["date"], "2026-06-02")

    @patch("apps.planner.services.OpenAIPlannerClient.generate")
    def test_rule_fallback_suggests_incomplete_fixed_daily_tasks(self, mock_generate):
        mock_generate.side_effect = RuntimeError("external API unavailable")
        Habit.objects.create(user=self.user, title="刷题")

        response = self.client.post(
            "/api/v1/planner/suggestions",
            {"planDate": "2026-06-03"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("固定打卡", response.data["data"]["suggestions"][0]["description"])
        self.assertIn("刷题", response.data["data"]["suggestions"][0]["title"])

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

    @override_settings(
        OPENAI_API_KEY="test-key",
        OPENAI_MODEL="test-model",
        OPENAI_BASE_URL="https://llm.example.com/v1",
    )
    @patch("openai.OpenAI")
    def test_openai_client_passes_base_url_and_uses_chat_completions(self, mock_openai):
        payload = {
            "summary": "ok",
            "suggestions": [
                {
                    "midTermGoalId": None,
                    "title": "测试建议",
                    "description": None,
                    "priority": "MEDIUM",
                }
            ],
        }
        mock_client = mock_openai.return_value
        mock_client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))]
        )

        result = OpenAIPlannerClient().generate(date(2026, 6, 3), [], [], [], {"incompleteHabits": []})

        self.assertEqual(result["summary"], "ok")
        mock_openai.assert_called_once_with(api_key="test-key", base_url="https://llm.example.com/v1")
        create_kwargs = mock_client.chat.completions.create.call_args.kwargs
        self.assertEqual(create_kwargs["model"], "test-model")
        self.assertEqual(create_kwargs["response_format"]["type"], "json_schema")
