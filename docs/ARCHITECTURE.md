# Architecture: daily-task-agent v1

## 1. 架构概览

v1 采用前后端分离架构：

```text
Vue 3 Web App
  -> REST API
Django Backend
  -> MySQL
  -> Planner Service
     -> OpenAI API
     -> Rule-based fallback
```

Planner Service 是 Django 后端内部模块，不单独部署。它优先使用 OpenAI SDK 生成结构化建议，外部 API 不可用时回落到规则逻辑。

## 2. 技术选型

Frontend:

- Vue 3：前端 UI 框架。
- Vite：开发服务器和构建工具。
- Vue Router：页面路由。
- Pinia：前端状态管理。
- Axios：HTTP 客户端。
- Element Plus：基础 UI 组件库。

Backend:

- Django：后端 Web 框架。
- Django REST Framework：REST API、序列化、校验。
- SimpleJWT：JWT 鉴权。
- MySQL：关系型数据存储。
- PyMySQL：Django 连接 MySQL。

AI:

- OpenAI Python SDK：调用外部 API 生成每日建议。
- Planner fallback：无 key、调用失败或响应不可用时使用规则版建议。

## 3. 前端目录结构

```text
frontend/
  package.json
  index.html
  vite.config.ts
  src/
    main.ts
    App.vue
    api/
      http.ts
      authApi.ts
      goalApi.ts
      taskApi.ts
      plannerApi.ts
    router/
      index.ts
    stores/
      authStore.ts
      goalStore.ts
      taskStore.ts
    views/
      LoginView.vue
      RegisterView.vue
      TodayView.vue
      GoalsView.vue
      PlannerView.vue
      SettingsView.vue
    components/
      AppLayout.vue
      TaskList.vue
      PlannerSuggestionPanel.vue
    types/
      auth.ts
      goal.ts
      task.ts
      planner.ts
    utils/
      date.ts
      token.ts
```

## 4. 后端目录结构

```text
backend/
  manage.py
  requirements.txt
  .env.example
  db/
    init-mysql.sql
  daily_task_agent/
    settings.py
    urls.py
    asgi.py
    wsgi.py
  apps/
    common/
      responses.py
      exception_handler.py
      middleware.py
      serializers.py
    users/
      models.py
      serializers.py
      views.py
      urls.py
      tests.py
    goals/
      models.py
      serializers.py
      views.py
      urls.py
      tests.py
    tasks/
      models.py
      serializers.py
      views.py
      urls.py
      tests.py
    planner/
      serializers.py
      services.py
      views.py
      urls.py
      tests.py
```

## 5. 后端模块职责

- `common`：统一响应、异常包装、CORS、通用 serializer 工具。
- `users`：自定义用户模型、注册、登录、当前用户信息。
- `goals`：长期目标和中期目标。
- `tasks`：每日任务、完成状态、完成情况统计。
- `planner`：OpenAI 建议生成、规则回落、建议采纳。

## 6. 核心数据模型

### User

- `id`
- `email`
- `password`
- `display_name`
- `is_active`
- `is_staff`
- `created_at`
- `updated_at`

### LongTermGoal

- `id`
- `user`
- `title`
- `description`
- `status`
- `created_at`
- `updated_at`

### MidTermGoal

- `id`
- `user`
- `long_term_goal`
- `title`
- `description`
- `status`
- `start_date`
- `target_date`
- `created_at`
- `updated_at`

### DailyTask

- `id`
- `user`
- `mid_term_goal`
- `task_date`
- `title`
- `description`
- `priority`
- `completed`
- `completed_at`
- `created_at`
- `updated_at`

## 7. REST API

API 前缀：`/api/v1`

响应结构：

```json
{
  "success": true,
  "message": "ok",
  "data": {},
  "timestamp": "2026-06-03T12:00:00Z"
}
```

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

Planner:

- `POST /planner/suggestions`
- `POST /planner/suggestions/adopt`

## 8. Planner Service 设计

输入：

- 当前用户。
- 计划日期。
- 活跃长期目标。
- 活跃中期目标。
- 最近若干天任务和完成情况。

OpenAI 调用：

- 使用 `OPENAI_API_KEY` 和 `OPENAI_MODEL`。
- 默认模型为 `gpt-5.4-mini`。
- 使用 Responses API。
- 使用 JSON Schema 约束输出结构。

输出结构：

- `planDate`
- `summary`
- `suggestions`
  - `midTermGoalId`
  - `title`
  - `description`
  - `priority`

回落策略：

1. 未配置 `OPENAI_API_KEY`。
2. OpenAI API 调用异常。
3. 响应无法解析为可用建议。

以上情况都会使用规则版 Planner：

- 最近未完成任务优先。
- 活跃中期目标按目标日期推进。
- 无目标时返回默认聚焦、深度工作、复盘建议。

## 9. 鉴权流程

1. 用户注册或登录成功后，后端返回 SimpleJWT access token。
2. 前端将 token 保存到本地存储。
3. Axios 请求拦截器附加 `Authorization: Bearer <token>`。
4. DRF JWTAuthentication 解析当前用户。
5. 所有业务查询必须按 `request.user` 隔离数据。

## 10. 开发阶段

1. 文档与范围确认。
2. 初始化 Vue 3 + Vite 前端项目。
3. 初始化 Django 后端项目。
4. 后端基础设施：MySQL 配置、统一响应、异常处理、JWT。
5. 用户认证模块。
6. 目标模块：长期目标、中期目标。
7. 每日任务模块：任务安排、完成状态、每日统计。
8. Planner Service：OpenAI 调用和规则回落。
9. 前端页面串联：登录、目标、每日任务、建议采纳。
10. 本地联调与 README 补充。
