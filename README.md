# Advocate Assistant 🇵🇰

**AI-Powered Legal Information and Advocate Referral Platform for Pakistan**

Advocate Assistant is an AI-powered legal assistance platform designed to help people understand legal information based on the Constitution of Pakistan (1973) and connect with advocates according to their legal needs.

The platform combines Retrieval-Augmented Generation (RAG), semantic search, and AI-powered case analysis to provide context-aware legal information and facilitate advocate referrals with user consent.

## Key Features

- **AI Legal Assistant:** Answers legal queries using the Constitution of Pakistan (1973) as its knowledge source.
- **Semantic Search:** Retrieves relevant constitutional provisions using vector embeddings and PostgreSQL with pgvector.
- **AI Case Summarization:** Generates structured summaries of user conversations.
- **Legal Category Classification:** Identifies relevant legal categories from user queries.
- **Advocate Matching:** Matches cases with advocates according to their legal specializations.
- **Consent-Based Referrals:** Requires explicit user consent before sharing case information.
- **Advocate Dashboard:** Allows advocates to review referred cases and participate in the referral and offer workflow.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL 16 |
| Vector Database | pgvector |
| AI Agent Framework | Agno |
| Large Language Model | Google Gemini |
| Embedding Model | Ollama (`nomic-embed-text`) |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT, bcrypt |
| Containerization | Docker, Docker Compose |

## System Architecture

The application uses a containerized architecture consisting of four services:

| Service | Responsibility |
|---|---|
| Database | Stores application data and vector embeddings. |
| Init | Initializes the database, runs migrations, creates the admin account, and loads the legal knowledge base. |
| Backend | Handles API requests, authentication, AI processing, and business logic. |
| Frontend | Provides the user and advocate interfaces. |

The backend and frontend are published as Docker Hub images, while PostgreSQL uses the pgvector Docker image.

Ollama runs on the host machine and provides the embedding model to the Dockerized application.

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
│   └── build_knowledge_base.py
│
├── data/
│   ├── extracted/
│   └── raw/
│
├── migrations_alembic/
├── .streamlit/
│
├── backend/
│   └── Dockerfile
├── frontend/
│   └── Dockerfile
│
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .dockerignore
├── .gitignore
└── README.md
```

## Prerequisites

Before running the application, install:

1. [Docker Desktop](https://www.docker.com/products/docker-desktop/)
2. [Git](https://git-scm.com/)
3. [Ollama](https://ollama.com/)
4. A Google Gemini API key.

**Important:** Ollama runs outside Docker on your host machine because the backend and initialization service connect to it through `host.docker.internal`.

Download the required embedding model:

```bash
ollama pull nomic-embed-text
```

Make sure Ollama is running before starting the application.

Verify the model is available:

```bash
ollama list
```

## Running the Application Using Docker Hub Images

The following instructions allow you to run the application without manually building the backend or frontend Docker images.

### 1. Clone the repository

```bash
git clone https://github.com/aqsatariq12/AdvocateAssist-AI.git
```

Navigate into the project directory:

```bash
cd AdvocateAssist-AI
```

### 2. Configure environment variables

Create a `.env` file from the provided example:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Open `.env` and configure the following variables:

| Variable | Required | Purpose |
|---|---|---|
| `POSTGRES_PASSWORD` | Yes | PostgreSQL database password |
| `SECRET_KEY` | Yes | Application security and JWT secret |
| `GEMINI_API_KEY` | Yes | Google Gemini API access |
| `ADMIN_EMAIL` | Yes | Initial administrator email |
| `ADMIN_PASSWORD` | Yes | Initial administrator password |
| `SMTP_HOST` | No | SMTP server hostname |
| `SMTP_PORT` | No | SMTP server port (default: 587) |
| `SMTP_SENDER_EMAIL` | No | Sender email address |
| `SMTP_PASSWORD` | No | SMTP authentication password |

Example `.env` configuration:

```env
POSTGRES_PASSWORD=your_secure_database_password
SECRET_KEY=your_long_random_secret_key
GEMINI_API_KEY=your_gemini_api_key

ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=your_secure_admin_password

SMTP_HOST=
SMTP_PORT=587
SMTP_SENDER_EMAIL=
SMTP_PASSWORD=
```

Use your own credentials instead of the example values.

**Security:** Never commit your `.env` file to GitHub or share it publicly.

### 3. Prepare Ollama

Ensure Ollama is running on your host machine.

Download the embedding model if you have not already:

```bash
ollama pull nomic-embed-text
```

The application connects to Ollama using:

```text
http://host.docker.internal:11434
```

The embedding model is required when building the Constitution knowledge base and performing semantic searches.

### 4. Pull Docker images

Download the published application images and PostgreSQL image:

```bash
docker compose pull
```

This retrieves the images specified in `docker-compose.yml`.

### 5. Start the application

Run:

```bash
docker compose up -d
```

Docker Compose starts the services in the required dependency order.

The initialization service runs before the backend becomes available.

**Automatic initialization process:**

When the application starts with a new database, the `init` service performs the following operations:

1. Waits until PostgreSQL is healthy.
2. Creates the database tables using SQLAlchemy models.
3. Runs Alembic database migrations.
4. Creates the initial administrator account if it does not already exist.
5. Checks whether the Constitution knowledge base is already loaded.
6. Downloads the extracted Constitution text from the GitHub repository if the knowledge base is missing.
7. Runs the knowledge-base building script to generate embeddings and store the documents in PostgreSQL using pgvector.

Once initialization completes successfully, the backend starts, followed by the frontend.

**Note:** The administrator credentials are used when creating the initial admin account. If the account already exists, the initialization process does not recreate it or reset its password.

The initialization process also requires internet access to retrieve the Constitution text from GitHub when the knowledge base is empty.

### 6. Verify running containers

Check the service status:

```bash
docker compose ps -a
```

Expected services:

| Container | Purpose |
|---|---|
| `advocateassist-db` | PostgreSQL database |
| `init` | One-time initialization |
| `advocateassist-backend` | FastAPI backend |
| `advocateassist-frontend` | Streamlit frontend |

**Important:** The `init` service is expected to exit after successful initialization. An exited initialization container is normal; check its exit code and logs to confirm success.

View initialization logs:

```bash
docker compose logs init
```

View all application logs:

```bash
docker compose logs -f
```

### 7. Access the application

After successful initialization, access the application through:

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

The frontend communicates with the backend through the internal Docker network using:

```text
http://backend:8000
```

## Docker Hub Images

The backend and frontend images are published on Docker Hub.

| Service | Docker Image |
|---|---|
| Backend | [advocateassist-backend](https://hub.docker.com/r/aqsatariq0900/advocateassist-backend) |
| Frontend | [advocateassist-frontend](https://hub.docker.com/r/aqsatariq0900/advocateassist-frontend) |
| Database | `pgvector/pgvector:pg16` |

Pull images individually if needed:

```bash
docker pull aqsatariq0900/advocateassist-backend:latest

docker pull aqsatariq0900/advocateassist-frontend:latest

docker pull pgvector/pgvector:pg16
```

## Database Persistence

PostgreSQL data is stored in a named Docker volume:

```text
advocateassist_data
```

This volume stores database tables, application records, and vector embeddings independently of the application containers.

You can verify the volume using:

```bash
docker volume ls
```

Inspect it using:

```bash
docker volume inspect advocateassist_data
```

**Important:** Database data persists even after stopping or removing the application containers.

The following command stops and removes containers without deleting the database volume:

```bash
docker compose down
```

Avoid using:

```bash
docker compose down -v
```

unless you intentionally want to delete the database volume and its stored data.

## Updating the Application

When new backend or frontend images are published to Docker Hub, update your local deployment using:

```bash
docker compose pull
```

Then recreate the application containers:

```bash
docker compose up -d
```

Check the updated services:

```bash
docker compose ps -a
```

Your existing PostgreSQL data remains stored in the named volume.

## Useful Docker Commands

**Check running containers:**

```bash
docker compose ps
```

**View all containers, including exited services:**

```bash
docker compose ps -a
```

**View all logs:**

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

**View database logs:**

```bash
docker compose logs -f db
```

**View initialization logs:**

```bash
docker compose logs init
```

**Stop containers:**

```bash
docker compose stop
```

**Start stopped containers:**

```bash
docker compose start
```

**Restart all services:**

```bash
docker compose restart
```

**Stop and remove containers:**

```bash
docker compose down
```

**Pull updated images:**

```bash
docker compose pull
```

**Start the application:**

```bash
docker compose up -d
```

## Troubleshooting

### 1. Backend cannot connect to Ollama

Ensure Ollama is running on the host machine and the required model is installed.

```bash
ollama list
```

Check the Ollama API:

```bash
curl http://localhost:11434/api/tags
```

### 2. Initialization service fails

Check its logs:

```bash
docker compose logs init
```

Verify:
- PostgreSQL is healthy.
- Your `.env` variables are configured correctly.
- Ollama is running.
- The embedding model is installed.
- GitHub is accessible when downloading the Constitution text.

### 3. Backend is not starting

Check backend logs:

```bash
docker compose logs backend
```

If initialization failed, resolve the underlying issue before restarting the backend.

### 4. Frontend cannot connect to backend

Check both services:

```bash
docker compose ps -a
```

```bash
docker compose logs backend
```

```bash
docker compose logs frontend
```

Ensure the backend has started successfully.

## Security Considerations

- Never expose API keys, database passwords, or application secrets.
- Keep `.env` out of version control.
- Use strong administrator credentials.
- Protect database backups and user information.
- Obtain explicit user consent before sharing case information with advocates.
- Use appropriate access controls for administrator, client, and advocate accounts.

## Future Improvements

- Expand the legal knowledge base beyond the Constitution of Pakistan.
- Improve legal document retrieval and contextual accuracy.
- Enhance advocate matching and referral workflows.
- Extend the platform with additional legal document support.

## Author

**Advocate Assistant**

An AI-powered legal information and advocate referral platform for Pakistan.

GitHub: https://github.com/aqsatariq12/AdvocateAssist-AI