CREATE DATABASE IF NOT EXISTS daily_task_agent
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'daily_task_agent'@'localhost'
  IDENTIFIED BY 'daily_task_agent';

CREATE USER IF NOT EXISTS 'daily_task_agent'@'127.0.0.1'
  IDENTIFIED BY 'daily_task_agent';

GRANT ALL PRIVILEGES ON daily_task_agent.* TO 'daily_task_agent'@'localhost';
GRANT ALL PRIVILEGES ON daily_task_agent.* TO 'daily_task_agent'@'127.0.0.1';

FLUSH PRIVILEGES;
