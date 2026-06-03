# AGENTS.md

本文件定义 Codex 在 `daily-task-agent` 项目中的开发约束。目标是持续、小步、可验证地推进，而不是一次性生成完整系统。

## 项目定位

`daily-task-agent` 是一个基于智能体的每日计划管理系统。v1 是本地运行的网页版应用，帮助用户维护长期目标、中期目标、每日任务，并由一个简单 Planner Agent 给出每日规划建议。v2 在此基础上新增每日固定打卡、本地文件夹导入与 LLM 草稿整理能力。

## Codex 工作原则

- 不要一次性大规模生成完整项目。
- 不要在没有确认需求的情况下引入复杂框架、复杂抽象或多 Agent 架构。
- 每次改动聚焦一个小目标，例如初始化前端、初始化后端、实现认证、实现目标模块、实现任务模块、实现 Planner Agent。
- 优先修改或新增与当前任务直接相关的文件。
- 先阅读现有代码和文档，再做实现。
- 业务代码改动后应尽量运行对应测试、构建或启动检查。
- 不要提交真实密钥、数据库密码、JWT secret、AI API key。
- 不要默认删除用户已有改动。

## 技术栈约束

### Frontend

- Vue 3
- Vite
- Vue Router
- Pinia
- Axios
- Element Plus

### Backend

- Django
- Django REST Framework
- MySQL
- REST API
- SimpleJWT auth

### AI

- Planner Agent 负责基于长期目标、中期目标、每日任务、固定打卡和最近完成情况生成每日规划建议。
- 可通过 OpenAI SDK 调用兼容 OpenAI API 的外部模型服务。
- 模型配置只通过环境变量或 `backend/.env` 提供，不要提交真实密钥。
- v2 不引入 LangGraph、CrewAI、AutoGen 等复杂多 Agent 框架。

## v1 范围

v1 应完成：

- 用户注册、登录、JWT 鉴权。
- 长期目标 CRUD。
- 中期目标 CRUD，并能关联长期目标。
- 每日任务手动创建、编辑、删除、勾选完成。
- 每日完成情况记录与查询。
- Planner Agent 生成简单每日规划建议。
- 用户可采纳建议生成任务，也可手动修改。

v1 不做：

- 多 Agent 协作。
- 自动日历同步。
- 移动端 App。
- 团队协作。
- 复杂项目管理功能，例如甘特图、依赖关系、工时统计。
- Docker Compose 生产化部署。
- 复杂推荐算法或长期记忆系统。

## v2 范围

v2 应完成：

- 每日固定任务打卡模块：创建、编辑、归档、今日勾选、备注、贡献热力图。
- Planner Agent 接入固定打卡上下文，并在外部 API 不可用时使用规则版兜底建议。
- 本地文件夹导入：扫描 `.md`、`.txt` 文件，由 LLM 或启发式规则生成导入草稿。
- 导入草稿必须由用户预览、编辑、勾选后再写入正式数据。
- 首页、设置页、统计页补充固定打卡和模型配置相关信息。

v2 不做：

- 固定任务的每周、每月、指定星期频率。
- 云端文件同步或远程仓库自动导入。
- LLM 自动直接写入正式目标、任务或打卡记录。
- 多用户协作审批流。

## 推荐目录结构

```text
daily-task-agent/
  AGENTS.md
  README.md
  docs/
    PRD.md
    ARCHITECTURE.md
  frontend/
    package.json
    index.html
    vite.config.ts
    src/
      main.ts
      App.vue
      router/
      stores/
      api/
      views/
      components/
      types/
      utils/
  backend/
    manage.py
    requirements.txt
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
      habits/
      planner/
      imports/
    db/
```

## 开发阶段

1. 文档与范围确认。
2. 初始化前后端空项目。
3. 后端基础设施：MySQL 配置、统一响应、异常处理、JWT。
4. 用户认证模块。
5. 目标模块：长期目标、中期目标。
6. 每日任务模块：任务安排、完成状态、每日记录。
7. Planner Agent：规则版或简单 LLM 调用版建议生成。
8. 前端页面串联：登录、目标、每日任务、建议采纳。
9. v2 固定打卡模块。
10. v2 Planner 打卡上下文集成。
11. v2 本地文件夹导入与草稿确认。
12. 本地联调与 README 补充。

## API 约定

- API 前缀建议使用 `/api/v1`。
- 使用 JSON 请求和响应。
- 需要登录的接口使用 `Authorization: Bearer <token>`。
- 后端返回统一错误结构，便于前端展示。

## 代码风格

- 后端按 Django app 组织业务模块，而不是按 views/serializers/models 横向铺开全部文件。
- 前端按 `views`、`components`、`stores`、`api`、`types` 分层。
- DTO、Entity、VO 或 Response 命名保持清晰，不混用职责。
- Planner Agent 的输入和输出结构要明确，方便后续替换实现。
