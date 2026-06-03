import json
from datetime import date
from pathlib import Path

from django.conf import settings
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError

from apps.goals.models import GoalStatus, LongTermGoal, MidTermGoal
from apps.habits.models import Habit, HabitCheckin
from apps.imports.models import ImportJob, ImportJobStatus
from apps.tasks.models import DailyTask, TaskPriority


SUPPORTED_EXTENSIONS = {".md", ".txt"}
IGNORED_DIRS = {".git", "node_modules", ".venv", "__pycache__", "dist"}


class FolderImportLLMClient:
    def __init__(self, api_key=None, model=None, base_url=None):
        self.api_key = api_key if api_key is not None else settings.OPENAI_API_KEY
        self.model = model or settings.OPENAI_MODEL
        self.base_url = base_url if base_url is not None else settings.OPENAI_BASE_URL

    def generate_draft(self, scanned):
        if not self.api_key:
            return heuristic_draft(scanned)

        from openai import OpenAI

        client_kwargs = {"api_key": self.api_key}
        if self.base_url:
            client_kwargs["base_url"] = self.base_url
        client = OpenAI(**client_kwargs)
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你负责把本地文件夹内容整理成 daily-task-agent 的导入草稿。"
                        "只提取明确出现的目标、任务和打卡记录，不要自动写入数据库。"
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(scanned, ensure_ascii=False),
                },
            ],
            response_format=json_schema_response_format("folder_import_draft", import_draft_schema()),
            max_tokens=4096,
        )
        return normalize_draft(response_text(response))


def import_draft_schema():
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["longTermGoals", "midTermGoals", "dailyTasks", "habitCheckins", "warnings"],
        "properties": {
            "longTermGoals": {
                "type": "array",
                "items": draft_object_schema(["title", "description"]),
            },
            "midTermGoals": {
                "type": "array",
                "items": draft_object_schema(["title", "description", "longTermGoalTitle"]),
            },
            "dailyTasks": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["title", "description", "taskDate", "priority"],
                    "properties": {
                        "title": {"type": "string"},
                        "description": {"type": ["string", "null"]},
                        "taskDate": {"type": ["string", "null"]},
                        "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]},
                    },
                },
            },
            "habitCheckins": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["title", "date", "completed", "note"],
                    "properties": {
                        "title": {"type": "string"},
                        "date": {"type": ["string", "null"]},
                        "completed": {"type": "boolean"},
                        "note": {"type": ["string", "null"]},
                    },
                },
            },
            "warnings": {"type": "array", "items": {"type": "string"}},
        },
    }


def json_schema_response_format(name, schema):
    return {
        "type": "json_schema",
        "json_schema": {
            "name": name,
            "strict": True,
            "schema": schema,
        },
    }


def draft_object_schema(fields):
    properties = {field: {"type": ["string", "null"]} for field in fields}
    properties["title"] = {"type": "string"}
    return {
        "type": "object",
        "additionalProperties": False,
        "required": fields,
        "properties": properties,
    }


def response_text(response):
    choices = getattr(response, "choices", None) or []
    for choice in choices:
        message = getattr(choice, "message", None)
        content = getattr(message, "content", None)
        if isinstance(content, str) and content.strip():
            return content
        if isinstance(content, list):
            chunks = []
            for item in content:
                value = item.get("text") if isinstance(item, dict) else getattr(item, "text", None)
                if value:
                    chunks.append(value)
            if chunks:
                return "".join(chunks)

    text = getattr(response, "output_text", None)
    if text:
        return text
    output = getattr(response, "output", None) or []
    chunks = []
    for item in output:
        for content in getattr(item, "content", []) or []:
            value = getattr(content, "text", None)
            if value:
                chunks.append(value)
    if chunks:
        return "".join(chunks)
    raise RuntimeError("OpenAI response did not include output text")


def create_import_job(user, folder_path):
    scanned = scan_folder(folder_path)
    try:
        draft = FolderImportLLMClient().generate_draft(scanned)
    except Exception as exc:
        draft = heuristic_draft(scanned)
        draft["warnings"].append(f"LLM 导入不可用，已使用基础草稿：{exc.__class__.__name__}")
    warnings = scanned["warnings"] + draft.get("warnings", [])
    job = ImportJob.objects.create(
        user=user,
        folder_path=str(scanned["folderPath"]),
        status=ImportJobStatus.DRAFT,
        draft=normalize_draft(draft),
        warnings=warnings,
        source_files=scanned["files"],
    )
    return job


def scan_folder(folder_path):
    root = Path(folder_path).expanduser().resolve()
    validate_allowed_root(root)
    if not root.exists() or not root.is_dir():
        raise ValidationError("folderPath must be an existing directory")

    files = []
    warnings = []
    for path in root.rglob("*"):
        if len(files) >= settings.IMPORT_MAX_FILES:
            warnings.append(f"达到文件数量上限：{settings.IMPORT_MAX_FILES}")
            break
        if should_ignore(path, root):
            continue
        if not path.is_file():
            continue
        relative = str(path.relative_to(root))
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            warnings.append(f"跳过不支持的文件：{relative}")
            continue
        size = path.stat().st_size
        if size > settings.IMPORT_MAX_FILE_BYTES:
            warnings.append(f"跳过过大的文件：{relative}")
            continue
        files.append(
            {
                "path": relative,
                "size": size,
                "content": path.read_text(encoding="utf-8", errors="ignore"),
            }
        )
    return {"folderPath": str(root), "files": files, "warnings": warnings}


def validate_allowed_root(path):
    allowed_roots = [Path(root).expanduser().resolve() for root in settings.IMPORT_ALLOWED_ROOTS]
    if not allowed_roots:
        return
    if not any(path == root or root in path.parents for root in allowed_roots):
        raise ValidationError("folderPath is outside IMPORT_ALLOWED_ROOTS")


def should_ignore(path, root):
    try:
        relative_parts = path.relative_to(root).parts
    except ValueError:
        return True
    return any(part.startswith(".") or part in IGNORED_DIRS for part in relative_parts)


def heuristic_draft(scanned):
    goals = []
    tasks = []
    for file_info in scanned["files"]:
        title = Path(file_info["path"]).stem.strip()
        if not title:
            continue
        content = file_info.get("content") or ""
        if "目标" in content or "goal" in content.lower():
            goals.append({"title": title, "description": content[:500]})
        else:
            tasks.append(
                {
                    "title": title,
                    "description": content[:500],
                    "taskDate": date.today().isoformat(),
                    "priority": TaskPriority.MEDIUM,
                }
            )
    return normalize_draft(
        {
            "longTermGoals": goals,
            "midTermGoals": [],
            "dailyTasks": tasks,
            "habitCheckins": [],
            "warnings": ["未配置 OPENAI_API_KEY，已使用文件名生成基础草稿。"],
        }
    )


def normalize_draft(draft_or_text):
    if isinstance(draft_or_text, str):
        draft = json.loads(draft_or_text)
    else:
        draft = draft_or_text or {}
    return {
        "longTermGoals": normalize_list(draft.get("longTermGoals")),
        "midTermGoals": normalize_list(draft.get("midTermGoals")),
        "dailyTasks": normalize_list(draft.get("dailyTasks")),
        "habitCheckins": normalize_list(draft.get("habitCheckins")),
        "warnings": [str(item) for item in draft.get("warnings", [])],
    }


def normalize_list(value):
    return [item for item in value or [] if isinstance(item, dict) and (item.get("title") or "").strip()]


def apply_import_job(user, job, selections):
    draft = normalize_draft(job.draft)
    created = {"longTermGoals": 0, "midTermGoals": 0, "dailyTasks": 0, "habitCheckins": 0}
    long_goal_by_title = {}

    for item in selected_items(draft["longTermGoals"], selections.get("longTermGoals")):
        goal = LongTermGoal.objects.create(
            user=user,
            title=item["title"].strip(),
            description=blank_to_none(item.get("description")),
            status=GoalStatus.ACTIVE,
        )
        long_goal_by_title[goal.title] = goal
        created["longTermGoals"] += 1

    for item in selected_items(draft["midTermGoals"], selections.get("midTermGoals")):
        long_goal = long_goal_by_title.get(item.get("longTermGoalTitle"))
        if long_goal is None and item.get("longTermGoalTitle"):
            long_goal = LongTermGoal.objects.filter(user=user, title=item["longTermGoalTitle"]).first()
        MidTermGoal.objects.create(
            user=user,
            long_term_goal=long_goal,
            title=item["title"].strip(),
            description=blank_to_none(item.get("description")),
            status=GoalStatus.ACTIVE,
        )
        created["midTermGoals"] += 1

    for item in selected_items(draft["dailyTasks"], selections.get("dailyTasks")):
        task_date = parse_date(item.get("taskDate") or "") or date.today()
        priority = item.get("priority") if item.get("priority") in TaskPriority.values else TaskPriority.MEDIUM
        DailyTask.objects.create(
            user=user,
            task_date=task_date,
            title=item["title"].strip(),
            description=blank_to_none(item.get("description")),
            priority=priority,
            completed=False,
        )
        created["dailyTasks"] += 1

    for item in selected_items(draft["habitCheckins"], selections.get("habitCheckins")):
        habit, _ = Habit.objects.get_or_create(user=user, title=item["title"].strip())
        checkin_date = parse_date(item.get("date") or "") or date.today()
        HabitCheckin.objects.update_or_create(
            user=user,
            habit=habit,
            date=checkin_date,
            defaults={
                "completed": bool(item.get("completed")),
                "note": blank_to_none(item.get("note")),
            },
        )
        created["habitCheckins"] += 1

    job.status = ImportJobStatus.APPLIED
    job.applied_at = timezone.now()
    job.save(update_fields=["status", "applied_at", "updated_at"])
    return created


def selected_items(items, indices):
    if indices is None:
        return items
    selected = []
    for index in indices:
        if 0 <= index < len(items):
            selected.append(items[index])
    return selected


def blank_to_none(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value
