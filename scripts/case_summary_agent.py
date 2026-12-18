
from agent import agent, TEST_USER_ID, TEST_SESSION_ID,DB_URL
from agno.agent import Agent
from agno.models.google import Gemini
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import os

load_dotenv()
engine = create_engine(DB_URL)


# Agent 2: Case Summary Agent
summary_agent = Agent(
    model=Gemini(
        id="gemini-3.1-flash-lite",
        temperature=0.0,
        api_key=os.getenv("GEMINI_API_KEY"),
    ),

    instructions=[
        "You are a Case Summary Agent for a Pakistani legal assistance platform.",

        "Your task is to read the complete conversation between a user and the Advocate Assistant and prepare a structured case summary for a lawyer.",

        "Use ONLY facts explicitly provided by the user in the conversation.",
        "Do not invent, assume, or add facts.",
        "Do not treat the AI assistant's suggestions or explanations as facts about the user's situation.",
        "If information is missing, write 'Not specified'.",
        "Clearly distinguish facts reported by the user from information provided by the AI assistant.",
        "Do not make legal conclusions or predict the outcome of the case.",
        "Do not omit important facts, dates, locations, parties, evidence, or concerns.",

        "Treat each separate legal incident as a separate case. Do not combine facts from unrelated problems discussed in the same conversation.",

"Only include a location in a case if the user explicitly connects that location to that particular incident.",

"Do not use an address or location mentioned in an unrelated problem to fill missing location information.",

"Use a neutral descriptive case title based on the facts. Do not write 'Not specified' if a suitable descriptive title can be created.",

"Do not label someone as a complainant unless the user has actually filed a complaint.",

"Do not classify a particular law as applicable or violated unless the conversation establishes that fact. Describe possible legal areas as potential areas for lawyer review.",

"Distinguish the approximate time of an incident from its exact calendar date.",

        "Include these sections in your summary:",
        "1. Case Title",
        "2. Legal Category",
        "3. Problem Description",
        "4. Original Incident",
        "5. Key Facts",
        "6. Parties Involved",
        "7. Date and Location",
        "8. Evidence Available",
        "9. Actions Taken So Far",
        "10. User's Concerns",
        "11. Legal Assistance Requested",
        "12. Missing Information",
        "13. Questions the Lawyer Should Clarify",

        "Return the summary in clear, professional language.",
    ],

    markdown=True,
)


def generate_case_summary(user_id, session_id):

    # Retrieve the complete conversation
    session = agent.get_session(
        session_id=session_id
    )

    if session is None:
        raise Exception("Session not found.")

    if str(session.user_id) != str(user_id):
        raise Exception("User ID does not match.")

    messages = agent.get_chat_history(
        session_id=session_id
    )

    # Convert messages into readable transcript text
    transcript_lines = []

    for index, message in enumerate(messages, start=1):

        role = message.role
        content = message.content

        transcript_lines.append(
            f"\nMessage {index} - {role.upper()}"
        )

        if content:
            transcript_lines.append(str(content))

        # Preserve assistant tool-call information
        if message.tool_calls:
            for tool_call in message.tool_calls:

                function = tool_call.get("function", {})

                transcript_lines.append(
                    "Tool call: "
                    + str(function.get("name", "Unknown"))
                )

                transcript_lines.append(
                    "Arguments: "
                    + str(function.get("arguments", ""))
                )

    transcript_text = "\n".join(transcript_lines)

    print("Transcript retrieved:", len(messages), "messages")
    print("\nGenerating case summary...\n")

    # Generate summary
    result = summary_agent.run(
        "Prepare a case summary from this complete conversation:\n\n"
        + transcript_text
    )

    case_summary = result.content

    if not case_summary:
        raise Exception("Case summary generation failed.")

    return {
        "user_id": str(user_id),
        "session_id": str(session_id),
        "transcript": transcript_text,
        "case_summary": case_summary,
        "message_count": len(messages),
    }

def save_case_referral(case_data, chat_session_id):

    with engine.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO case_referrals (
                    user_id,
                    chat_session_id,
                    agno_session_id,
                    case_summary,
                    consent_status,
                    referral_status
                )
                VALUES (
                    :user_id,
                    :chat_session_id,
                    :agno_session_id,
                    :case_summary,
                    'pending',
                    'awaiting_consent'
                )
            """),
            {
                "user_id": int(case_data["user_id"]),
                "chat_session_id": chat_session_id,
                "agno_session_id": case_data["session_id"],
                "case_summary": case_data["case_summary"],
            }
        )

    print("Case referral saved successfully.")


def main():

    # Step 1: Generate the case summary
    case_data = generate_case_summary(
        user_id=TEST_USER_ID,
        session_id=TEST_SESSION_ID,
    )

    # Step 2: Save the referral in PostgreSQL
    save_case_referral(
        case_data,
        chat_session_id=TEST_SESSION_ID,
    )

    # Step 3: Display the summary
    print("\n========== CASE SUMMARY ==========\n")
    print(case_data["case_summary"])


if __name__ == "__main__":
    main()
