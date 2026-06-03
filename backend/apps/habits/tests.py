from datetime import date, timedelta

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.goals.models import MidTermGoal
from apps.habits.models import Habit, HabitCheckin


class HabitApiTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            email="habit@example.com",
            password="secret123",
            display_name="Habit User",
        )
        self.other_user = User.objects.create_user(
            email="other-habit@example.com",
            password="secret123",
            display_name="Other User",
        )
        self.goal = MidTermGoal.objects.create(user=self.user, title="Read papers")
        self.client.force_authenticate(self.user)

    def test_create_update_archive_and_list_habits(self):
        create_response = self.client.post(
            "/api/v1/habits",
            {
                "title": "读论文",
                "description": "每天读一篇论文",
                "status": "ACTIVE",
                "color": "#2f80ed",
                "sortOrder": 10,
                "midTermGoalId": self.goal.id,
            },
            format="json",
        )

        self.assertEqual(create_response.status_code, 200)
        habit_id = create_response.data["data"]["id"]
        self.assertEqual(create_response.data["data"]["title"], "读论文")
        self.assertEqual(create_response.data["data"]["midTermGoalId"], self.goal.id)
        self.assertIn("createdAt", create_response.data["data"])

        update_response = self.client.put(
            f"/api/v1/habits/{habit_id}",
            {
                "title": "读论文和笔记",
                "description": "",
                "status": "ACTIVE",
                "color": "#27ae60",
                "sortOrder": 20,
                "midTermGoalId": None,
            },
            format="json",
        )

        self.assertEqual(update_response.status_code, 200)
        self.assertIsNone(update_response.data["data"]["description"])
        self.assertIsNone(update_response.data["data"]["midTermGoalId"])
        self.assertEqual(update_response.data["data"]["sortOrder"], 20)

        list_response = self.client.get("/api/v1/habits")

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(len(list_response.data["data"]), 1)
        self.assertEqual(list_response.data["data"][0]["id"], habit_id)

        delete_response = self.client.delete(f"/api/v1/habits/{habit_id}")

        self.assertEqual(delete_response.status_code, 200)
        self.assertEqual(delete_response.data["message"], "archived")
        self.assertEqual(Habit.objects.get(id=habit_id).status, "ARCHIVED")

    def test_checkin_is_idempotent_user_scoped_and_contributions_are_complete(self):
        habit = Habit.objects.create(user=self.user, title="刷题", color="#2f80ed")
        other_habit = Habit.objects.create(user=self.other_user, title="Other habit")

        forbidden_response = self.client.patch(
            f"/api/v1/habits/{other_habit.id}/checkins/2026-06-03",
            {"completed": True},
            format="json",
        )
        self.assertEqual(forbidden_response.status_code, 404)

        first_response = self.client.patch(
            f"/api/v1/habits/{habit.id}/checkins/2026-06-03",
            {"completed": True, "note": "完成 2 道题"},
            format="json",
        )
        second_response = self.client.patch(
            f"/api/v1/habits/{habit.id}/checkins/2026-06-03",
            {"completed": False, "note": ""},
            format="json",
        )

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 200)
        self.assertFalse(second_response.data["data"]["completed"])
        self.assertIsNone(second_response.data["data"]["note"])
        self.assertEqual(HabitCheckin.objects.filter(user=self.user, habit=habit).count(), 1)

        contributions_response = self.client.get(
            "/api/v1/habits/contributions",
            {"startDate": "2026-06-02", "endDate": "2026-06-04"},
        )

        self.assertEqual(contributions_response.status_code, 200)
        self.assertEqual(contributions_response.data["data"]["summary"]["totalDays"], 3)
        self.assertEqual(contributions_response.data["data"]["days"][1]["date"], "2026-06-03")
        self.assertEqual(contributions_response.data["data"]["days"][1]["completedCount"], 0)
        self.assertEqual(contributions_response.data["data"]["days"][1]["totalCount"], 1)

    def test_today_endpoint_returns_active_habits_with_checkin_state_and_streak(self):
        habit = Habit.objects.create(user=self.user, title="工作", color="#2f80ed")
        HabitCheckin.objects.create(
            user=self.user,
            habit=habit,
            date=date(2026, 6, 1),
            completed=True,
        )
        HabitCheckin.objects.create(
            user=self.user,
            habit=habit,
            date=date(2026, 6, 2),
            completed=True,
        )

        response = self.client.get("/api/v1/habits/today", {"date": "2026-06-03"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["date"], "2026-06-03")
        self.assertEqual(response.data["data"]["items"][0]["title"], "工作")
        self.assertFalse(response.data["data"]["items"][0]["checkin"]["completed"])
        self.assertEqual(response.data["data"]["items"][0]["streak"], 2)


class HabitModelTests(APITestCase):
    def test_unique_checkin_per_user_habit_and_date(self):
        User = get_user_model()
        user = User.objects.create_user(
            email="unique@example.com",
            password="secret123",
            display_name="Unique",
        )
        habit = Habit.objects.create(user=user, title="写作")
        HabitCheckin.objects.create(user=user, habit=habit, date=date.today(), completed=True)

        with self.assertRaises(Exception):
            HabitCheckin.objects.create(user=user, habit=habit, date=date.today(), completed=False)
