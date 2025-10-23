# 🧠 Project: Multi-Product Live Chat Support System

This system enables users to initiate live support chats categorized by products, routed to the right agents in real time. It includes queueing, claiming, WebSockets, and multi-product awareness.

---

## 📦 BACKEND (FastAPI + PostgreSQL + WebSocket + SQS)

> Language: Python
> Stack: FastAPI, PostgreSQL, WebSocket, Boto3, SQLAlchemy (optional)

---

### ✅ 1. Core Features to Implement

#### 🔹 1.1 Chat Request Submission Endpoint

- Implement a POST endpoint `/chat/request` to:

  - Accept user metadata (name, email, product, issue details)
  - Store request in PostgreSQL
  - Generate a unique `chat_session_id` or `websocket_key`
  - Send an SQS message with full payload

#### 🔹 1.2 WebSocket Session Handling

- WebSocket route: `/ws/chat/{chat_session_id}`

  - Should accept connection from either user or agent
  - Maintain an in-memory or Redis-based mapping: `chat_session_id → active sockets`
  - Handle `send` and `receive` messages
  - Store each message to a `chat_messages` table

#### 🔹 1.3 SQS Consumer + Agent Notification

- Background task to consume messages from SQS

  - Deserialize and fan out messages to all agents subscribed to that product
  - Only agents supporting the product should receive the request
  - Update in-memory queue position for each product

#### 🔹 1.4 Claim Chat Logic

- REST endpoint: `/chat/claim/{chat_session_id}`

  - Mark session as `claimed` in PostgreSQL
  - Save `agent_id` as `claimed_by`
  - Notify all other agents to disable the "Claim" button
  - Notify user with "Agent XYZ is connected"

#### 🔹 1.5 Live Messaging

- Chat continues over WebSocket between agent and user
- Save each message to DB
- Include message typing indicator events (optional)

#### 🔹 1.6 Chat End Logic

- REST endpoint: `/chat/end/{chat_session_id}`

  - Agent or user can trigger
  - Update chat session with final status (`resolved`, etc)
  - Optionally capture rating or feedback
  - Close WebSocket sessions

---

### 📚 Database Tables (PostgreSQL)

#### `chat_sessions`

| Field               | Type      | Description                 |
| ------------------- | --------- | --------------------------- |
| id                  | UUID      | Primary Key                 |
| product             | Text      | Product selected            |
| user_name           | Text      | User's name                 |
| user_email          | Text      | User's email                |
| description         | Text      | Issue brief                 |
| severity            | Text      | Low, Medium, High           |
| chat_session_id     | UUID      | Used to map WebSocket       |
| status              | Enum      | waiting, in_progress, ended |
| claimed_by_agent_id | UUID      | Nullable                    |
| created_at          | Timestamp |                             |
| ended_at            | Timestamp | Nullable                    |

#### `chat_messages`

| Field           | Type      | Description         |
| --------------- | --------- | ------------------- |
| id              | UUID      |                     |
| chat_session_id | UUID      | FK to chat_sessions |
| sender_type     | Enum      | user / agent        |
| sender_id       | UUID      | Nullable            |
| message         | Text      |                     |
| timestamp       | Timestamp |                     |

#### `agents`

| Field    | Type                   |
| -------- | ---------------------- |
| id       | UUID                   |
| name     | Text                   |
| status   | Enum (available, busy) |
| products | Array of strings       |

### ✅ 1. SQS Setup

- Create an **SQS queue per product**:

  - `ProductAQueue`, `ProductBQueue`, ...

- Optional: SNS topic per product → queue

### ✅ 2. PostgreSQL

- RDS instance (or local dev PostgreSQL)
- Make sure credentials are stored securely in `.env` or AWS Secrets Manager

### ✅ 3. Agent + User Deployment (Web + FastAPI)

- Recommend Dockerized FastAPI & frontend
- Host on EC2, ECS, or even Elastic Beanstalk
- Use WebSocket-friendly gateway (Nginx, ALB, or FastAPI’s native server with Uvicorn/Gunicorn)

---

## 🧠 BONUS IDEAS (Optional / Stretch Goals)

- Redis Pub/Sub to broadcast across backend instances
- Chatbot fallback before agent joins
- Transcripts downloadable post-chat
- Analytics dashboard for agents and product managers
- Agent load balancing (next available agent, etc.)
