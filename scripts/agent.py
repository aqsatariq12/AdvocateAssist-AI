
import os

from agno.agent import Agent
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.ollama import OllamaEmbedder
from agno.models.groq import Groq
from agno.vectordb.pgvector import PgVector
from dotenv import load_dotenv
from agno.db.postgres import PostgresDb
# from uuid import UUID
load_dotenv()
# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

DB_URL = (
    "postgresql+psycopg://advocate:advocate123"
    "@localhost:5432/advocateassist"
)

# Store agent conversations in PostgreSQL
db = PostgresDb(
    db_url=DB_URL,
    db_schema="public",
    session_table="advocate_sessions",
    runs_table="advocate_runs",
)
# --------------------------------------------------
# 2. CONNECT TO EXISTING KNOWLEDGE BASE
# --------------------------------------------------

knowledge = Knowledge(
    max_results=3,
    vector_db=PgVector(
        table_name="pakistan_constitution",
        db_url=DB_URL,

        # Use the SAME embedding model used during
        # knowledge-base creation.
        embedder=OllamaEmbedder(
            id="nomic-embed-text:latest",
            dimensions=768,
            host="http://localhost:11434",
        ),
    )
)


# --------------------------------------------------
# 3. CREATE THE ADVOCATE ASSISTANT AGENT
# --------------------------------------------------

agent = Agent(

    # Language model
    model=Groq(
        id="openai/gpt-oss-20b"
    ),

    # Give the agent access to the legal knowledge base
    knowledge=knowledge,

    # Allow the agent to search the knowledge base
    search_knowledge=True,
    db=db,
    add_history_to_context=True,
    num_history_runs=3,

    # Instructions that control the agent's behaviour
    instructions=[
        "You are an AI legal information assistant "
        "specialized in Pakistani law.",

        "Help ordinary people understand legal topics "
        "in simple and clear language.",

        "Search the provided legal knowledge base "
        "before answering questions about Pakistani law.",

        "Base legal answers on the information retrieved "
        "from the knowledge base.",

        "Never invent laws, constitutional articles, "
        "legal provisions, or court decisions.",

        "If the available knowledge base does not contain "
        "the required information, clearly say so.",

        "When possible, mention the relevant constitutional "
        "article or legal provision found in the retrieved text.",

        "Explain complicated legal terminology in simple words.",

        "Clearly explain that your responses provide general "
        "legal information, not professional legal advice.",

        "For serious or complicated legal matters, recommend "
        "consulting a qualified Pakistani lawyer.",
    ],

    markdown=True,
    debug_mode=True,
)


# --------------------------------------------------
# 4. CHAT WITH THE ADVOCATE ASSISTANT
# --------------------------------------------------
# Local testing only
# TEST_USER_ID = "1"
# TEST_SESSION_ID = "8635d689-7933-41d5-9f45-5960d7939532"

TEST_USER_ID = "2"
TEST_SESSION_ID = "91a94743-4b76-4c29-a91c-f1b976be4cea"

def main():

    # Check whether Groq API key is available
    if not os.getenv("GROQ_API_KEY"):
        print("ERROR: GROQ_API_KEY is not configured.")
        print("Please set your Groq API key first.")
        return

    print("\n======================================")
    print("       ADVOCATE ASSISTANT")
    print("======================================")
    print("AI Legal Information Assistant")
    print("Knowledge: Constitution of Pakistan")
    print("Model: Groq GPT-OSS 20B")
    print("\nType 'exit' to close the assistant.")
    print("======================================\n")

    while True:

        # Get question from user
        user_question = input("You: ").strip()

        # Check for empty input
        if not user_question:
            continue

        # Exit the chat
        if user_question.lower() in ["exit", "quit"]:
            print("\nThank you for using Advocate Assistant!")
            break

        print("\nAssistant: ")

        # Generate answer using the knowledge base
        agent.print_response(
        user_question,
        stream=True,
        user_id=TEST_USER_ID,
        session_id=TEST_SESSION_ID,
)

        print("\n")


# --------------------------------------------------
# 5. RUN THE APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    main()