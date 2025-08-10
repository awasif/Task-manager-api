# Task Management API

A lightweight but powerful Task Management System API built with FastAPI, SQLAlchemy, and Celery. This project allows users to manage projects and tasks, with features including JWT authentication, advanced filtering, and asynchronous email notifications.

## Features

-   **User Authentication**: Secure signup and JWT token-based login.
-   **Project Management**: Full CRUD (Create, Read, Update, Delete) operations for projects.
-   **Task Management**: Full CRUD operations for tasks with status and priority tracking.
-   **Advanced Filtering & Sorting**: Filter tasks by status, priority, due date, and project. Sort results by priority or due date.
-   **Pagination**: Efficiently handle large sets of tasks.
-   **Background Jobs**: Asynchronous email notifications for task assignments and status changes using Celery and Redis.
-   **Scheduled Tasks**: Daily email summaries of overdue tasks sent to users via Celery Beat.

---

## Tech Stack

-   **Backend**: FastAPI, Python 3.11
-   **Database**: SQLAlchemy, SQLite (for local development)
-   **Authentication**: JWT (JSON Web Tokens), Passlib (for hashing)
-   **Async Tasks**: Celery, Redis
-   **Migrations**: Alembic (optional)

---

## Local Setup & Installation

**Prerequisites:**
-   Python 3.11
-   Redis

**Instructions:**

1.  **Clone the repository:**
    ```bash
    git clone <YOUR_GITHUB_REPO_URL>
    cd task-manager-api
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # Create the environment using Python 3.11
    py -3.11 -m venv .venv

    # Activate it (on Windows)
    .\.venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the application:**
    You will need three separate terminals for the full application.

    * **Terminal 1: Run the FastAPI Server**
        ```bash
        uvicorn app.main:app --reload
        ```

    * **Terminal 2: Run the Celery Worker**
        ```bash
        celery -A app.core.celery_app worker --loglevel=info
        ```

    * **Terminal 3: Run the Celery Beat Scheduler**
        ```bash
        celery -A app.core.celery_app beat --loglevel=info
        ```

The API will be available at `http://127.0.0.1:8000` and the interactive documentation at `http://127.0.0.1:8000/docs`.

---

## API Usage Example

**1. Get an Authentication Token**

First, sign up a user via `POST /api/v1/auth/signup`. Then, log in to get a bearer token.

**Request:** `POST /api/v1/auth/login`
**Body (form-data):**
-   `username`: your-email@example.com
-   `password`: your-password

**2. Sample cURL Request (Create a Project)**

```bash
curl -X POST "[http://127.0.0.1:8000/api/v1/projects/](http://127.0.0.1:8000/api/v1/projects/)" \
-H "Authorization: Bearer <YOUR_JWT_TOKEN>" \
-H "Content-Type: application/json" \
-d '{"name": "New Website Launch", "description": "All tasks for the new website."}'
