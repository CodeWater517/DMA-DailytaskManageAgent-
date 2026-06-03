import json
from datetime import timedelta

from django.conf import settings
from rest_framework.exceptions import ValidationError

from apps.goals.models import GoalStatus, LongTermGoal, MidTermGoal
from apps.habits.models import Habit, HabitCheckin, HabitStatus
from apps.tasks.models import DailyTask, TaskPriority


class OpenAIPlannerClient:
    def __init__(self, api_key=None, model=None, base_url=None):
        self.api_key = api_key if api_key is not None else settings.OPENAI_API_KEY
        self.model = model or settings.OPENAI_MODEL
        self.base_url = base_url if base_url is not None else settings.OPENAI_BASE_URL

    def generate(self, plan_date, long_term_goals, mid_term_goals, recent_tasks, habit_context=None):
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")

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
                        "你是 daily-task-agent 的 Planner Agent。"
                        "请基于用户目标、固定打卡和最近完成情况，生成当天可执行的每日计划建议。"
                        "只返回符合 JSON Schema 的中文结果，不要编造不存在的目标 ID。"
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        build_openai_context(
                            plan_date,
                            long_term_goals,
                            mid_term_goals,
                            recent_tasks,
                            habit_context or {},
                        ),
                        ensure_ascii=False,
                    ),
                },
            ],
            response_format=json_schema_response_format("daily_task_plan", planner_response_schema()),
            max_tokens=2048,
        )
        return normalize_openai_payload(response_text(response), mid_term_goals)


def planner_response_schema():
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["summary", "suggestions"],
        "properties": {
            "summary": {"type": "string"},
            "suggestions": {
                "type": "array",
                "minItems": 1,
                "maxItems": settings.PLANNER_MAX_SUGGESTIONS,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["midTermGoalId", "title", "description", "priority"],
                    "properties": {
                        "midTermGoalId": {"type": ["integer", "null"]},
                        "title": {"type": "string"},
                        "description": {"type": ["string", "null"]},
                        "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]},
                    },
                },
            },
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


def build_openai_context(plan_date, long_term_goals, mid_term_goals, recent_tasks, habit_context=None):
    return {
        "planDate": plan_date.isoformat(),
        "constraints": {
            "maxSuggestions": settings.PLANNER_MAX_SUGGESTIONS,
            "allowedPriorities": ["LOW", "MEDIUM", "HIGH"],
            "language": "zh-CN",
        },
        "longTermGoals": [
            {
                "id": goal.id,
                "title": goal.title,
                "description": goal.description,
                "status": goal.status,
            }
            for goal in long_term_goals
        ],
        "midTermGoals": [
            {
                "id": goal.id,
                "longTermGoalId": goal.long_term_goal_id,
                "title": goal.title,
                "description": goal.description,
                "status": goal.status,
                "startDate": goal.start_date.isoformat() if goal.start_date else None,
                "targetDate": goal.target_date.isoformat() if goal.target_date else None,
            }
            for goal in mid_term_goals
        ],
        "recentTasks": [
            {
                "id": task.id,
                "midTermGoalId": task.mid_term_goal_id,
                "taskDate": task.task_date.isoformat(),
                "title": task.title,
                "description": task.description,
                "priority": task.priority,
                "completed": task.completed,
            }
            for task in recent_tasks
        ],
        "habits": habit_context or {},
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


def normalize_openai_payload(text, mid_term_goals):
    payload = json.loads(text)
    valid_goal_ids = {goal.id for goal in mid_term_goals}
    suggestions = []
    for item in payload.get("suggestions", []):
        title = (item.get("title") or "").strip()
        if not title:
            continue
        mid_goal_id = item.get("midTermGoalId")
        if mid_goal_id not in valid_goal_ids:
            mid_goal_id = None
        priority = item.get("priority")
        if priority not in TaskPriority.values:
            priority = TaskPriority.MEDIUM
        description = item.get("description")
        if isinstance(description, str):
            description = description.strip() or None
        suggestions.append(
            {
                "midTermGoalId": mid_goal_id,
                "title": title[:200],
                "description": description,
                "priority": priority,
            }
        )
    if not suggestions:
        raise RuntimeError("OpenAI response did not include usable suggestions")
    return {
        "summary": (payload.get("summary") or "已生成每日规划建议。").strip(),
        "suggestions": suggestions[: settings.PLANNER_MAX_SUGGESTIONS],
    }


class PlannerService:
    def __init__(self, openai_client=None):
        self.openai_client = openai_client or OpenAIPlannerClient()

    def generate(self, user, plan_date):
        long_term_goals = list(
            LongTermGoal.objects.filter(user=user, status=GoalStatus.ACTIVE).order_by("-updated_at")
        )
        mid_term_goals = list(
            MidTermGoal.objects.filter(user=user, status=GoalStatus.ACTIVE).order_by("target_date", "-updated_at")
        )
        recent_tasks = list(
            DailyTask.objects.filter(
                user=user,
                task_date__gte=plan_date - timedelta(days=settings.PLANNER_RECENT_DAYS),
                task_date__lte=plan_date - timedelta(days=1),
            ).order_by("-task_date", "created_at")
        )
        habit_context = build_habit_context(user, plan_date)

        try:
            ai_payload = self.openai_client.generate(
                plan_date,
                long_term_goals,
                mid_term_goals,
                recent_tasks,
                habit_context,
            )
            return {
                "planDate": plan_date.isoformat(),
                "summary": ai_payload["summary"],
                "suggestions": ai_payload["suggestions"],
            }
        except Exception:
            rule_payload = build_rule_plan(plan_date, long_term_goals, mid_term_goals, recent_tasks, habit_context)
            return {
                "planDate": plan_date.isoformat(),
                "summary": rule_payload["summary"],
                "suggestions": rule_payload["suggestions"],
            }

    def adopt(self, user, plan_date, suggestions):
        tasks = []
        for suggestion in suggestions:
            mid_goal_id = suggestion.get("midTermGoalId")
            mid_goal = None
            if mid_goal_id is not None:
                try:
                    mid_goal = MidTermGoal.objects.get(id=mid_goal_id, user=user)
                except MidTermGoal.DoesNotExist as exc:
                    raise ValidationError("Mid-term goal does not belong to current user") from exc
            description = suggestion.get("description")
            if isinstance(description, str):
                description = description.strip() or None
            tasks.append(
                DailyTask.objects.create(
                    user=user,
                    task_date=plan_date,
                    mid_term_goal=mid_goal,
                    title=suggestion["title"].strip(),
                    description=description,
                    priority=suggestion.get("priority") or TaskPriority.MEDIUM,
                    completed=False,
                )
            )
        return tasks


def build_habit_context(user, plan_date):
    habits = list(
        Habit.objects.filter(user=user, status=HabitStatus.ACTIVE).order_by("sort_order", "created_at")
    )
    recent_start = plan_date - timedelta(days=settings.PLANNER_RECENT_DAYS)
    recent_checkins = list(
        HabitCheckin.objects.filter(
            user=user,
            habit__in=habits,
            date__gte=recent_start,
            date__lte=plan_date - timedelta(days=1),
        ).order_by("-date", "habit__sort_order", "habit__created_at")
    )
    today_checkins = {
        checkin.habit_id: checkin
        for checkin in HabitCheckin.objects.filter(user=user, habit__in=habits, date=plan_date)
    }
    today_habits = []
    incomplete_habits = []
    for habit in habits:
        checkin = today_checkins.get(habit.id)
        completed = bool(checkin and checkin.completed)
        item = {
            "id": habit.id,
            "title": habit.title,
            "description": habit.description,
            "midTermGoalId": habit.mid_term_goal_id,
            "completedToday": completed,
            "streak": habit_streak(user, habit, plan_date),
        }
        today_habits.append(item)
        if not completed:
            incomplete_habits.append(item)
    return {
        "todayHabits": today_habits,
        "incompleteHabits": incomplete_habits,
        "recentCheckins": [
            {
                "habitId": checkin.habit_id,
                "title": checkin.habit.title,
                "date": checkin.date.isoformat(),
                "completed": checkin.completed,
                "note": checkin.note,
            }
            for checkin in recent_checkins
        ],
    }


def habit_streak(user, habit, plan_date):
    streak = 0
    cursor = plan_date
    today_completed = HabitCheckin.objects.filter(user=user, habit=habit, date=plan_date, completed=True).exists()
    if not today_completed:
        cursor -= timedelta(days=1)
    while HabitCheckin.objects.filter(user=user, habit=habit, date=cursor, completed=True).exists():
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def build_rule_plan(plan_date, long_term_goals, mid_term_goals, recent_tasks, habit_context=None):
    suggestions = []
    for habit in (habit_context or {}).get("incompleteHabits", [])[:2]:
        add_if_room(
            suggestions,
            {
                "midTermGoalId": habit.get("midTermGoalId"),
                "title": f"完成固定打卡：{habit['title']}",
                "description": "这是今天尚未完成的固定打卡，建议优先完成以保持节奏。",
                "priority": TaskPriority.HIGH,
            },
        )

    for task in [task for task in recent_tasks if not task.completed][:2]:
        add_if_room(
            suggestions,
            {
                "midTermGoalId": task.mid_term_goal_id,
                "title": f"继续完成：{task.title}",
                "description": "这是最近未完成的任务，建议今天优先补上或拆小推进。",
                "priority": TaskPriority.HIGH,
            },
        )

    for goal in mid_term_goals:
        if len(suggestions) >= settings.PLANNER_MAX_SUGGESTIONS:
            break
        description = (
            "围绕该中期目标完成一个清晰、可交付的小步骤。"
            if goal.target_date is None
            else f"目标日期：{goal.target_date.isoformat()}，今天完成一个可交付推进动作。"
        )
        add_if_room(
            suggestions,
            {
                "midTermGoalId": goal.id,
                "title": f"推进：{goal.title}",
                "description": description,
                "priority": priority_for(plan_date, goal),
            },
        )

    if not suggestions:
        suggestions.extend(
            [
                {
                    "midTermGoalId": None,
                    "title": "梳理今天最重要的 3 件事",
                    "description": "先把注意力集中到最有价值的行动上。",
                    "priority": TaskPriority.HIGH,
                },
                {
                    "midTermGoalId": None,
                    "title": "完成一个 30 分钟深度工作块",
                    "description": "选择一个对长期目标有帮助的任务，关掉干扰专注推进。",
                    "priority": TaskPriority.MEDIUM,
                },
                {
                    "midTermGoalId": None,
                    "title": "复盘今天的完成情况",
                    "description": "记录完成和未完成原因，为明天计划提供依据。",
                    "priority": TaskPriority.LOW,
                },
            ]
        )

    completed = len([task for task in recent_tasks if task.completed])
    total = len(recent_tasks)
    summary = (
        f"当前有 {len(long_term_goals)} 个长期目标、{len(mid_term_goals)} 个活跃中期目标；"
        f"最近 {settings.PLANNER_RECENT_DAYS} 天完成 {completed}/{total} 个任务。"
        f"建议今天安排 {min(len(suggestions), settings.PLANNER_MAX_SUGGESTIONS)} 个聚焦行动。"
    )
    return {
        "summary": summary,
        "suggestions": suggestions[: settings.PLANNER_MAX_SUGGESTIONS],
    }


def add_if_room(suggestions, suggestion):
    if len(suggestions) < settings.PLANNER_MAX_SUGGESTIONS:
        suggestions.append(suggestion)


def priority_for(plan_date, goal):
    if goal.target_date is None:
        return TaskPriority.MEDIUM
    days_left = (goal.target_date - plan_date).days
    if days_left <= 7:
        return TaskPriority.HIGH
    return TaskPriority.MEDIUM
