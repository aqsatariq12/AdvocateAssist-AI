# Advocate Assistant

AI-powered legal information and advocate referral platform for Pakistan.

## Technology Stack

- **Backend:** FastAPI, Python
- **Frontend:** Streamlit
- **Database:** PostgreSQL + pgvector
- **AI Agent:** Agno
- **LLM:** Google Gemini
- **Embeddings:** Ollama (`nomic-embed-text`)
- **Database Migrations:** Alembic
- **Containerization:** Docker and Docker Compose

## Project Features

- AI-powered legal information assistant based on the Constitution of Pakistan (1973).
- Semantic search using PostgreSQL and pgvector.
- AI-generated case summaries.
- Advocate referral based on legal specialization.
- User consent before sharing case information with advocates.
- Advocate referral and offer workflow.

## Project Structure

```text
AdvocateAssist-AI/
│
├── backend/
├── frontend/
├── scripts/
├── data/
├── migrations_alembic/
├── .streamlit/
├── .env.example
├── .dockerignore
├── .gitignore
├── backend/Dockerfile
├── frontend/Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Requirements

- Docker Desktop
- Docker Compose
- Docker Hub account
- Google Gemini API key
- Ollama installed on the host machine
- `nomic-embed-text` embedding model

## Run Using Docker Hub Images

### 1. Clone the repository

```bash
git clone https://github.com/aqsatariq12/AdvocateAssist-AI.git
cd AdvocateAssist-AI
```

### 2. Configure environment variables

Create your environment file:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Update `.env` with your own credentials:

- `GEMINI_API_KEY`
- `SECRET_KEY`
- `POSTGRES_PASSWORD`
- `DOCKER_DB_URL`
- SMTP configuration

Use the same database password in `POSTGRES_PASSWORD` and `DOCKER_DB_URL`.

### 3. Start Ollama

Install and start Ollama on the host machine.

Pull the embedding model:

```bash
ollama pull nomic-embed-text
```

Docker Compose connects to the host Ollama service using `host.docker.internal`.

### 4. Pull Docker images

```bash
docker compose pull
```

### 5. Initialize the database

A fresh PostgreSQL database requires the project's database schema and Constitution knowledge base to be initialized before the application can work fully.

Follow the project's Alembic migration and knowledge-base setup instructions before using the application.

### 6. Start the application

```bash
docker compose up -d
```

### 7. Access the application

| Service            | URL                        |
| ------------------ | -------------------------- |
| Streamlit Frontend | http://localhost:8501      |
| FastAPI Backend    | http://localhost:8000      |
| API Documentation  | http://localhost:8000/docs |

## Useful Docker Commands

Check running containers:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Stop containers:

```bash
docker compose stop
```

Start containers:

```bash
docker compose start
```

Stop and remove containers:

```bash
docker compose down
```

**Note:** Do not use `docker compose down -v` unless you intentionally want to remove the associated database volume and its data.

## Docker Hub Images

- Backend: `aqsatariq0900/advocateassist-backend:latest`
- Frontend: `aqsatariq0900/advocateassist-frontend:latest`

## Security Notes

- Never commit `.env` or expose API keys and passwords.
- Use your own credentials when configuring the application.
- Do not upload private database backups or user information to public repositories.

## License

Add your project's license information here.
