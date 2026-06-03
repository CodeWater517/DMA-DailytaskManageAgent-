# daily-task-agent

`daily-task-agent` 是一个本地运行的每日计划管理 Web 应用。用户可以维护长期目标、中期目标和每日任务，后端 Planner Service 会结合目标与最近完成情况生成每日建议。

v1 采用前后端分离：

- Frontend: Vue 3 + Vite + Vue Router + Pinia + Axios + Element Plus
- Backend: Django + Django REST Framework + SimpleJWT
- Database: MySQL
- AI: OpenAI Python SDK 调用外部 API，未配置或调用失败时回落到规则版 Planner

## v1 核心功能

- 用户注册、登录、JWT 鉴权。
- 长期目标 CRUD。
- 中期目标 CRUD，并可关联长期目标。
- 每日任务创建、编辑、删除、勾选完成。
- 最近完成情况统计。
- Planner 根据目标和最近任务生成每日建议。
- 用户可采纳建议生成每日任务，也可手动修改任务。

## v1 不做什么

- 不做多 Agent 协作。
- 不做自动日历同步。
- 不做移动端 App。
- 不做团队协作。
- 不做复杂项目管理功能，例如甘特图、依赖关系、工时统计。
- 不做 Docker Compose 生产化部署。

## 项目结构

```text
daily-task-agent/
  AGENTS.md
  README.md
  docs/
    PRD.md
    ARCHITECTURE.md
  frontend/
    package.json
    vite.config.ts
    src/
      api/
      components/
      router/
      stores/
      types/
      utils/
      views/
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
      users/
      goals/
      tasks/
      planner/
```

## 本地运行

前置依赖：

- Python 3.14+
- Node.js 20+ 和 npm
- MySQL 8+
- OpenAI API key，可选；没有 key 时 Planner 会自动使用规则版建议

### 1. 初始化 MySQL

```bash
mysql -uroot -p < backend/db/init-mysql.sql
```

默认数据库：

```text
database: daily_task_agent
username: daily_task_agent
password: daily_task_agent
```

### 2. 启动后端

```bash
cd backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver 0.0.0.0:8080
```

后端默认运行在 `http://localhost:8080`。

常用环境变量：

```text
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DB_NAME=daily_task_agent
DB_USERNAME=daily_task_agent
DB_PASSWORD=daily_task_agent
DB_HOST=127.0.0.1
DB_PORT=3306
JWT_EXPIRATION_MS=604800000
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.4-mini
PLANNER_RECENT_DAYS=7
PLANNER_MAX_SUGGESTIONS=5
CORS_ALLOWED_ORIGINS=http://localhost:5173
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在 `http://localhost:5173`，Vite 会将 `/api` 代理到 `http://localhost:8080`。

## API 约定

API 前缀：`/api/v1`

所有成功和失败响应都使用统一结构：

```json
{
  "success": true,
  "message": "ok",
  "data": {},
  "timestamp": "2026-06-03T12:00:00Z"
}
```

需要登录的接口使用：

```text
Authorization: Bearer <token>
```

主要接口：

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `GET /goals/long-term`
- `POST /goals/long-term`
- `PUT /goals/long-term/{id}`
- `DELETE /goals/long-term/{id}`
- `GET /goals/mid-term`
- `POST /goals/mid-term`
- `PUT /goals/mid-term/{id}`
- `DELETE /goals/mid-term/{id}`
- `GET /tasks?date=YYYY-MM-DD`
- `GET /tasks/summary?startDate=YYYY-MM-DD&endDate=YYYY-MM-DD`
- `POST /tasks`
- `PUT /tasks/{id}`
- `PATCH /tasks/{id}/completion`
- `DELETE /tasks/{id}`
- `POST /planner/suggestions`
- `POST /planner/suggestions/adopt`

## Planner Agent

v1 的 Planner 是 Django 后端内部服务，不单独部署。

生成建议时：

1. 读取当前用户的活跃长期目标、中期目标和最近任务。
2. 如果配置了 `OPENAI_API_KEY`，使用 OpenAI Python SDK 调用 Responses API，并要求模型返回结构化 JSON。
3. 如果没有配置 key、外部 API 调用失败、或返回内容不可用，则回落到规则版 Planner。
4. 返回 `summary` 和 `suggestions`，字段保持前端兼容的 camelCase。

## 测试

后端：

```bash
cd backend
. .venv/bin/activate
python manage.py test apps
```

前端：

```bash
cd frontend
npm run build
```

## 文档

- [产品需求文档](docs/PRD.md)
- [架构设计文档](docs/ARCHITECTURE.md)
- [Codex 开发约束](AGENTS.md)
