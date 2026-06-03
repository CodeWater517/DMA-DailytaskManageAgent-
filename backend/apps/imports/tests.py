import tempfile
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APITestCase

from apps.goals.models import LongTermGoal, MidTermGoal
from apps.imports.models import ImportJob
from apps.tasks.models import DailyTask


class FolderImportApiTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            email="import@example.com",
            password="secret123",
            display_name="Import User",
        )
        self.other_user = User.objects.create_user(
            email="other-import@example.com",
            password="secret123",
            display_name="Other Import",
        )
        self.client.force_authenticate(self.user)

    @patch("apps.imports.services.FolderImportLLMClient.generate_draft")
    def test_folder_import_creates_preview_draft_without_applying(self, mock_generate):
        mock_generate.return_value = {
            "longTermGoals": [{"title": "成为 AI 工程师", "description": "长期方向"}],
            "midTermGoals": [{"title": "完成 Django v2", "description": "", "longTermGoalTitle": "成为 AI 工程师"}],
            "dailyTasks": [{"title": "整理 README", "description": "", "taskDate": "2026-06-03", "priority": "MEDIUM"}],
            "habitCheckins": [{"title": "读论文", "date": "2026-06-03", "completed": True, "note": "读完一篇"}],
            "warnings": ["跳过 unsupported.pdf"],
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "plan.md").write_text("# 长期目标\n成为 AI 工程师", encoding="utf-8")
            (root / "note.txt").write_text("今天整理 README", encoding="utf-8")
            (root / "unsupported.pdf").write_text("ignored", encoding="utf-8")

            response = self.client.post(
                "/api/v1/imports/folder",
                {"folderPath": str(root)},
                format="json",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["status"], "DRAFT")
        self.assertEqual(response.data["data"]["draft"]["longTermGoals"][0]["title"], "成为 AI 工程师")
        self.assertIn("unsupported.pdf", response.data["data"]["warnings"][0])
        self.assertEqual(LongTermGoal.objects.count(), 0)
        self.assertEqual(ImportJob.objects.filter(user=self.user).count(), 1)
        mock_generate.assert_called_once()

    @patch("apps.imports.services.FolderImportLLMClient.generate_draft")
    def test_folder_import_falls_back_to_heuristic_draft_when_llm_fails(self, mock_generate):
        mock_generate.side_effect = RuntimeError("provider unavailable")

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "todo.txt").write_text("整理固定打卡需求", encoding="utf-8")

            response = self.client.post(
                "/api/v1/imports/folder",
                {"folderPath": str(root)},
                format="json",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["status"], "DRAFT")
        self.assertEqual(response.data["data"]["draft"]["dailyTasks"][0]["title"], "todo")
        self.assertIn("LLM 导入不可用", response.data["data"]["warnings"][-1])

    @override_settings(IMPORT_ALLOWED_ROOTS=["/tmp/allowed-import-root"])
    def test_folder_import_rejects_path_outside_allowed_roots(self):
        response = self.client.post(
            "/api/v1/imports/folder",
            {"folderPath": "/tmp/not-allowed"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data["success"])

    def test_apply_import_creates_only_selected_records_for_current_user(self):
        job = ImportJob.objects.create(
            user=self.user,
            folder_path="/tmp/demo",
            status="DRAFT",
            draft={
                "longTermGoals": [{"title": "长期目标 A", "description": "A"}],
                "midTermGoals": [{"title": "中期目标 A", "description": "B", "longTermGoalTitle": "长期目标 A"}],
                "dailyTasks": [{"title": "每日任务 A", "description": "", "taskDate": "2026-06-03", "priority": "HIGH"}],
                "habitCheckins": [{"title": "固定打卡 A", "date": "2026-06-03", "completed": True, "note": ""}],
                "warnings": [],
            },
            warnings=[],
        )
        other_job = ImportJob.objects.create(
            user=self.other_user,
            folder_path="/tmp/other",
            status="DRAFT",
            draft={"longTermGoals": [{"title": "Private"}], "midTermGoals": [], "dailyTasks": [], "habitCheckins": [], "warnings": []},
            warnings=[],
        )

        forbidden_response = self.client.post(f"/api/v1/imports/{other_job.id}/apply", {}, format="json")
        self.assertEqual(forbidden_response.status_code, 404)

        response = self.client.post(
            f"/api/v1/imports/{job.id}/apply",
            {
                "longTermGoals": [0],
                "midTermGoals": [0],
                "dailyTasks": [0],
                "habitCheckins": [0],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["created"]["longTermGoals"], 1)
        self.assertEqual(response.data["data"]["created"]["midTermGoals"], 1)
        self.assertEqual(response.data["data"]["created"]["dailyTasks"], 1)
        self.assertEqual(response.data["data"]["created"]["habitCheckins"], 1)
        self.assertEqual(LongTermGoal.objects.filter(user=self.user).count(), 1)
        self.assertEqual(MidTermGoal.objects.filter(user=self.user).count(), 1)
        self.assertEqual(DailyTask.objects.filter(user=self.user).count(), 1)
        self.assertEqual(ImportJob.objects.get(id=job.id).status, "APPLIED")
