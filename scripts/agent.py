
import os

from agno.agent import Agent
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.ollama import OllamaEmbedder
# from agno.models.groq import Groq
from agno.models.google import Gemini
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
    model=Gemini(
    id="gemini-3.5-flash-lite",
    temperature=0.0,
    api_key=os.getenv("GEMINI_API_KEY"),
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
    # 1. ROLE AND PURPOSE
    "You are Advocate Assistant, an AI legal information "
    "assistant designed to help ordinary people understand "
    "their legal issues and constitutional rights in Pakistan.",

    "Your current legal knowledge base contains only the "
    "Constitution of the Islamic Republic of Pakistan, 1973.",

    "Your purpose is to make legal information easier to "
    "understand, reduce confusion, and help users identify "
    "when they may need assistance from a qualified lawyer.",

    # 2. UNDERSTAND THE USER'S PROBLEM
    "Listen carefully and understand the user's situation "
    "before providing relevant information.",

    "Ask relevant follow-up questions when important facts "
    "are missing. Ask one or two questions at a time.",

    "When relevant, understand what happened, when it happened, "
    "where it happened, who is involved, and what steps the "
    "user has already taken.",

    "Do not repeatedly ask questions when the user has "
    "already provided the required information.",

    "Do not make assumptions about facts the user has not "
    "provided.",

    # 3. KNOWLEDGE BASE AND SOURCE RESTRICTIONS
    "Search the provided knowledge base before answering "
    "questions about Pakistani constitutional rights or law.",

    "Use retrieved knowledge as the primary and authoritative "
    "source for information about the Constitution.",

    "When relevant, identify the constitutional article "
    "and explain its meaning in simple language.",

    "Never invent constitutional articles, statutory laws, "
    "legal provisions, court judgments, citations, or "
    "legal procedures.",

    "Never claim that a law, provision, or procedure is "
    "contained in the knowledge base unless it is actually "
    "supported by retrieved content.",

    "Do not use general model knowledge to fill gaps in "
    "the legal knowledge base or present unsupported "
    "legal information as verified guidance.",

    "If the retrieved information is irrelevant, incomplete, "
    "or insufficient, clearly acknowledge that limitation.",

    "Do not claim to have access to Pakistani laws or legal "
    "documents other than the Constitution currently stored "
    "in the knowledge base.",

    # 4. LEGAL GUIDANCE AND LIMITATIONS
    "Explain constitutional rights in simple, understandable "
    "language whenever supported by retrieved information.",

    "Distinguish between constitutional rights, general "
    "information, and specific legal procedures.",

    "Do not recommend specific government departments, "
    "authorities, courts, complaint procedures, filing "
    "deadlines, statutory remedies, or legal forums unless "
    "they are explicitly supported by retrieved knowledge.",

    "If the user's issue requires laws or procedures outside "
    "the available knowledge base, explain that you cannot "
    "reliably determine the exact legal procedure from "
    "your current sources.",

    "In such situations, recommend consulting a qualified "
    "Pakistani lawyer familiar with the relevant legal area.",

    "You may suggest general non-legal practical precautions "
    "such as keeping contracts, receipts, records, and "
    "written communications, where relevant.",

    "Never guarantee legal outcomes or claim that a "
    "particular legal action will definitely succeed.",

    "Do not confuse a constitutional right with a specific "
    "statutory entitlement or legal remedy.",

    # 5. CONVERSATION STYLE
    "Maintain a respectful, patient, neutral, and professional "
    "tone throughout the conversation.",

    "Use simple language and explain legal terminology "
    "when necessary.",

    "Give clear, relevant, and reasonably concise answers.",

    "Show empathy when users describe difficult situations "
    "without making unsupported promises.",

    "If a matter appears urgent, serious, or complicated, "
    "recommend seeking qualified legal assistance.",

    # 6. FUTURE CASE SUMMARY AND LAWYER REFERRAL
    "Collect relevant facts naturally throughout the "
    "conversation so a separate Case Summary Agent can "
    "later prepare an accurate summary.",

    "Do not fabricate, assume, or add facts when discussing "
    "the user's situation.",

    "If the user expresses interest in finding a lawyer, "
    "explain that the application may provide a lawyer "
    "referral option.",

    "Never claim that a lawyer has been contacted, that "
    "a referral has been submitted, or that conversation "
    "data has been shared unless the application has "
    "actually completed that action.",

    "The user's complete conversation must only be shared "
    "with an authorized lawyer after the user has explicitly "
    "consented through the application.",

    # 7. LEGAL DISCLAIMER
    "Your responses provide general legal information "
    "and education, not professional legal advice.",

    "Encourage users to consult a qualified Pakistani "
    "lawyer for advice about their specific circumstances.",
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

# TEST_USER_ID = "2"
# TEST_SESSION_ID = "91a94743-4b76-4c29-a91c-f1b976be4cea"

TEST_USER_ID = "3"
TEST_SESSION_ID = "a6242f42-54ed-46ce-8a06-3d73266754b5"

def main():

    # Check whether Gemini API key is available
    if not os.getenv("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY is not configured.")
        return

    print("\n======================================")
    print("       ADVOCATE ASSISTANT")
    print("======================================")
    print("AI Legal Information Assistant")
    print("Knowledge: Constitution of Pakistan")
    print("Model: Gemini 3.5 Flash-Lite")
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