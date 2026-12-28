# Advocate Assistant

AI-powered legal information and advocate referral platform for Pakistan.

Advocate Assistant helps users understand legal information based on the Constitution of Pakistan (1973), generate case summaries, and connect with advocates according to their legal specialization.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| Vector Database | pgvector |
| AI Agent Framework | Agno |
| Large Language Model | Google Gemini |
| Embedding Model | Ollama (`nomic-embed-text`) |
| Database Migrations | Alembic |
| Containerization | Docker, Docker Compose |

## Features

- AI-powered legal information assistant based on the Constitution of Pakistan (1973).
- Semantic search using PostgreSQL and pgvector.
- AI-generated case summaries.
- Legal category and advocate specialization matching.
- User consent before sharing case information.
- Advocate referrals based on legal specialization.
- Advocate review of referred cases and offer workflow.

## Project Structure

```text
AdvocateAssist-AI/
│
├── backend/
│   ├── agents/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   └── services/
│
├── frontend/
│   ├── components/
│   ├── services/
│   ├── styles/
│   └── views/
│
├── scripts/
├── data/
│   ├── extracted/
│   └── raw/
│
├── migrations_alembic/
├── .streamlit/
│
├── backend/Dockerfile
├── frontend/Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .dockerignore
├── .gitignore
└── README.md
```

## Requirements

Before running the application, install:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Docker Compose (included with Docker Desktop)
- [Ollama](https://ollama.com/)
- Google Gemini API key

You also need the Ollama embedding model:

```bash
ollama pull nomic-embed-text
```

Ollama must be running on the host machine because the Dockerized backend connects to it through `host.docker.internal:11434`.

## Run Using Docker Hub Images

The backend and frontend Docker images are publicly available on Docker Hub.

### 1. Clone the repository

```bash
git clone https://github.com/aqsatariq12/AdvocateAssist-AI.git
```

Move into the project directory:

```bash
cd AdvocateAssist-AI
```

### 2. Configure environment variables

Create your `.env` file from the example:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your own credentials.

Required configuration includes:

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key |
| `SECRET_KEY` | Application security secret |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `DOCKER_DB_URL` | Database connection used by Docker backend |
| `SMTP_HOST` | Email server host |
| `SMTP_PORT` | Email server port |
| `SMTP_SENDER_EMAIL` | Sender email address |
| `SMTP_PASSWORD` | Email account/app password |

Use the same PostgreSQL password in `POSTGRES_PASSWORD` and `DOCKER_DB_URL`.

Never share your `.env` file or commit it to GitHub.

### 3. Prepare Ollama

Start Ollama on your host machine and download the embedding model:

```bash
ollama pull nomic-embed-text
```

The Dockerized backend uses:

```text
http://host.docker.internal:11434
```

### 4. Prepare the database volume

The Docker Compose configuration uses an external persistent volume named `advocateassist_data`.

Create it before starting the application:

```bash
docker volume create advocateassist_data
```

This volume stores PostgreSQL data independently of the application containers.

### 5. Initialize the database

**Important:** The Docker images contain the application code, not an initialized PostgreSQL database or the Constitution knowledge-base records.

A fresh installation requires:

- PostgreSQL database schema initialization using the project's Alembic migrations.
- Constitution of Pakistan (1973) knowledge-base ingestion and vector generation.

These initialization tasks must be completed before using the application with a new, empty database.

The Docker images do not automatically import the existing database or knowledge-base records.

### 6. Pull the Docker images

Download the published images:

```bash
docker compose pull
```

### 7. Start the application

Run:

```bash
docker compose up -d
```

Check the running containers:

```bash
docker compose ps
```

### 8. Access the application

Once the containers are running, open:

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

## Docker Hub Images

The application images are published on Docker Hub:

| Image | Repository |
|---|---|
| Backend | [advocateassist-backend](https://hub.docker.com/r/aqsatariq0900/advocateassist-backend) |
| Frontend | [advocateassist-frontend](https://hub.docker.com/r/aqsatariq0900/advocateassist-frontend) |

Pull images individually if needed:

```bash
docker pull aqsatariq0900/advocateassist-backend:latest
docker pull aqsatariq0900/advocateassist-frontend:latest
```

PostgreSQL uses the official pgvector image:

```text
pgvector/pgvector:pg16
```

## Useful Docker Commands

**Check running containers:**

```bash
docker compose ps
```

**View application logs:**

```bash
docker compose logs -f
```

**View backend logs:**

```bash
docker compose logs -f backend
```

**View frontend logs:**

```bash
docker compose logs -f frontend
```

**Stop containers:**

```bash
docker compose stop
```

**Start stopped containers:**

```bash
docker compose start
```

**Stop and remove containers:**

```bash
docker compose down
```

**Pull updated images:**

```bash
docker compose pull
```

**Restart the application:**

```bash
docker compose restart
```

**Important:** Avoid `docker compose down -v` unless you intentionally want to remove associated Docker volumes and database data.

## Security

- Never commit `.env` files or expose API keys and passwords.
- Use your own credentials when configuring the application.
- Keep database backups private.
- Do not upload user information or private database records to public repositories.
- Use strong secrets and passwords for deployment.

## Author

**Advocate Assistant**  
AI-powered legal information and advocate referral platform for Pakistan.