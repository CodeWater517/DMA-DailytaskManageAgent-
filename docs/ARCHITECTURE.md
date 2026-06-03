# Architecture: daily-task-agent

## 1. 架构概览

当前版本采用前后端分离架构：

```text
Vue 3 Web App
  -> REST API
Django Backend
  -> MySQL
  -> Planner Service
     -> OpenAI-compatible API
     -> Rule-based fallback
  -> Folder Import Service
```

Planner Service 和 Folder Import Service 都是 Django 后端内部模块，不单独部署。Planner 优先使用 OpenAI SDK 生成结构化建议，外部 API 不可用时回落到规则逻辑；文件夹导入会先生成草稿，用户确认后才写入正式数据。

## 2. 技术选型

Frontend:

- Vue 3、Vite、Vue Router、Pinia、Axios、Element Plus。

Backend:

- Django、Django REST Framework、SimpleJWT。
- MySQL + PyMySQL。
- `python-dotenv` 自动读取 `backend/.env`。

AI:

- OpenAI Python SDK。
- `OPENAI_BASE_URL` 支持兼容 OpenAI SDK 的外部模型服务。
- Planner 和导入均保留无 key/失败回落。

## 3. 后端模块

- `common`：统一响应、异常包装、CORS、通用 serializer 工具。
- `users`：自定义用户模型、注册、登录、当前用户信息。
- `goals`：长期目标和中期目标。
- `tasks`：每日任务、完成状态、完成情况统计。
- `habits`：每日固定任务、打卡记录、贡献热力图数据。
- `imports`：本地文件夹扫描、LLM 导入草稿、草稿应用。
- `planner`：OpenAI 建议生成、打卡上下文、规则回落、建议采纳。

## 4. 核心模型

- `User`：用户身份，使用 email 登录。
- `LongTermGoal`：长期目标。
- `MidTermGoal`：中期目标，可关联长期目标。
- `DailyTask`：指定日期的一次性任务。
- `Habit`：每天固定要做的小任务，可关联中期目标。
- `HabitCheckin`：某个固定任务在某天的完成记录，同一用户、habit、日期唯一。
- `ImportJob`：本地文件夹导入任务，保存扫描结果、草稿、警告和应用状态。

## 5. REST API

API 前缀：`/api/v1`

Auth:

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`

Goals:

- `GET /goals/long-term`
- `POST /goals/long-term`
- `PUT /goals/long-term/{id}`
- `DELETE /goals/long-term/{id}`
- `GET /goals/mid-term`
- `POST /goals/mid-term`
- `PUT /goals/mid-term/{id}`
- `DELETE /goals/mid-term/{id}`

Tasks:

- `GET /tasks?date=YYYY-MM-DD`
- `GET /tasks/summary?startDate=YYYY-MM-DD&endDate=YYYY-MM-DD`
- `POST /tasks`
- `PUT /tasks/{id}`
- `PATCH /tasks/{id}/completion`
- `DELETE /tasks/{id}`

Habits:

- `GET /habits`
- `POST /habits`
- `PUT /habits/{id}`
- `DELETE /habits/{id}`
- `GET /habits/today?date=YYYY-MM-DD`
- `PATCH /habits/{id}/checkins/{date}`
- `GET /habits/contributions?startDate=YYYY-MM-DD&endDate=YYYY-MM-DD`

Imports:

- `POST /imports/folder`
- `GET /imports/{jobId}`
- `POST /imports/{jobId}/apply`

Planner:

- `POST /planner/suggestions`
- `POST /planner/suggestions/adopt`

## 6. Planner 设计

输入：

- 当前用户。
- 计划日期。
- 活跃长期目标和中期目标。
- 最近若干天任务和完成情况。
- 今日固定打卡状态和最近打卡记录。

回落策略：

- 未配置 `OPENAI_API_KEY`。
- OpenAI-compatible API 调用异常。
- 响应无法解析为可用建议。

规则版 Planner 优先补今日未完成固定打卡，再处理最近未完成任务，最后推进活跃中期目标。

## 7. 文件夹导入设计

输入：

- 后端本机可访问的文件夹路径。

处理：

- 只读取 `.md` 和 `.txt`。
- 忽略隐藏目录、`.git`、`node_modules`、`.venv`、`dist`。
- 限制文件数量和单文件大小。
- 若配置 `IMPORT_ALLOWED_ROOTS`，路径必须在允许根目录下。
- LLM 输出导入草稿，用户选择后应用。

输出草稿：

- `longTermGoals`
- `midTermGoals`
- `dailyTasks`
- `habitCheckins`
- `warnings`

## 8. 鉴权和数据隔离

1. 用户注册或登录成功后，后端返回 SimpleJWT access token。
2. 前端将 token 保存到本地存储。
3. Axios 请求拦截器附加 `Authorization: Bearer <token>`。
4. DRF JWTAuthentication 解析当前用户。
5. 所有业务查询必须按 `request.user` 隔离数据。
