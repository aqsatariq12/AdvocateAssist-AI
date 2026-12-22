
from agent import agent, TEST_USER_ID, TEST_SESSION_ID,DB_URL
from agno.agent import Agent
from agno.models.google import Gemini
from dotenv import load_dotenv
from sqlalchemy import create_engine, func, select, update
from sqlalchemy.orm import Session
from email_service import send_referral_email
import os
import sys
from pathlib import Path

# The database models live in <project root>/backend/models. Make the project root importable.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.models import CaseReferral, LawyerProfile, User

load_dotenv()
engine = create_engine(DB_URL, pool_pre_ping=True)


# Agent 2: Case Summary Agent
summary_agent = Agent(
    model=Gemini(
        id="gemini-3.5-flash-lite",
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
    """Save a new case referral (uses the CaseReferral model - no SQL text)."""

    with Session(engine) as db:

        referral = CaseReferral(
            user_id=int(case_data["user_id"]),
            chat_session_id=chat_session_id,
            agno_session_id=case_data["session_id"],
            case_summary=case_data["case_summary"],
            consent_status="pending",
            referral_status="awaiting_consent",
        )

        db.add(referral)
        db.commit()
        referral_id = referral.id

    print("Case referral saved successfully.")
    return referral_id


def get_case_referral(referral_id):

    with Session(engine) as db:

        referral = db.get(CaseReferral, int(referral_id))

        if referral is None:
            raise Exception("Referral not found.")

        return {
            "id": referral.id,
            "user_id": referral.user_id,
            "chat_session_id": referral.chat_session_id,
            "agno_session_id": referral.agno_session_id,
            "case_summary": referral.case_summary,
            "consent_status": referral.consent_status,
            "consent_scope": referral.consent_scope,
            "referral_status": referral.referral_status,
        }


def get_authorized_advocate(specialization):

    with Session(engine) as db:

        row = db.execute(
            select(User.id, User.email, LawyerProfile.full_name, LawyerProfile.specialization)
            .join(LawyerProfile, LawyerProfile.user_id == User.id)
            .where(
                User.role == "lawyer",
                User.is_active.is_(True),
                User.is_verified.is_(True),
                LawyerProfile.verification_status == "approved",
                LawyerProfile.specialization == specialization,
            )
            .order_by(User.id)
            .limit(1)
        ).first()

    if row is None:
        raise Exception("No authorized advocate found for this specialization.")

    return {
        "advocate_user_id": row.id,
        "email": row.email,
        "full_name": row.full_name,
        "specialization": row.specialization,
    }

def get_referral_transcript(referral):

    if referral["consent_status"] != "granted":
        raise Exception("User consent is required.")

    session = agent.get_session(
        session_id=referral["agno_session_id"]
    )

    if session is None:
        raise Exception("Original conversation not found.")

    if str(session.user_id) != str(referral["user_id"]):
        raise Exception("Conversation ownership verification failed.")

    messages = agent.get_chat_history(
        session_id=referral["agno_session_id"]
    )

    if not messages:
        raise Exception("Conversation transcript not found.")

    # Only what the user and the assistant said. Messages that only contain tool calls
    # (for example "search_knowledge_base") have no text and are skipped.
    transcript_lines = []
    number = 0

    for message in messages:

        if message.role not in ("user", "assistant"):
            continue

        text_content = str(message.content).strip() if message.content else ""

        if not text_content:
            continue

        number += 1
        transcript_lines.append(f"\nMessage {number} - {message.role.upper()}")
        transcript_lines.append(text_content)

    return "\n".join(transcript_lines)


def update_consent(referral_id, decision):

    if decision not in ("granted", "declined"):
        raise ValueError("Invalid consent decision.")

    # Prepare values in Python
    if decision == "granted":
        consent_scope = "summary_and_complete_transcript"
        new_referral_status = "ready_for_matching"
        is_granted = True
    else:
        consent_scope = None
        new_referral_status = "cancelled"
        is_granted = False

    with Session(engine) as db:

        updated = db.execute(
            update(CaseReferral)
            .where(
                CaseReferral.id == referral_id,
                CaseReferral.consent_status == "pending",
            )
            .values(
                consent_status=decision,
                consent_scope=consent_scope,
                consented_at=func.now() if is_granted else None,
                referral_status=new_referral_status,
                updated_at=func.now(),
            )
            .returning(CaseReferral.id)
        ).first()

        db.commit()

    if updated:
        print("Consent decision saved successfully.")
    else:
        print("Referral not found or consent already decided.")


def send_referral_to_advocate(referral_id, specialization):

    # 1. Retrieve referral
    referral = get_case_referral(referral_id)

    # 2. Verify explicit consent
    if referral["consent_status"] != "granted":
        raise Exception("Cannot send email. User consent is not granted.")

    if referral["consent_scope"] != "summary_and_complete_transcript":
        raise Exception("Consent does not cover the summary and transcript.")

    if referral["referral_status"] != "ready_for_matching":
        raise Exception("Referral is not ready for advocate matching.")

    # 3. Retrieve complete conversation
    transcript = get_referral_transcript(referral)

    # 4. Find an authorized advocate
    advocate = get_authorized_advocate(specialization)

    # 5. Send summary and transcript
    send_referral_email(
        advocate_email=advocate["email"],
        case_summary=referral["case_summary"],
        transcript=transcript,
        referral_id=referral_id
    )

    # 6. Update referral status after successful email delivery
    with Session(engine) as db:

        updated = db.execute(
            update(CaseReferral)
            .where(
                CaseReferral.id == referral_id,
                CaseReferral.consent_status == "granted",
                CaseReferral.consent_scope == "summary_and_complete_transcript",
                CaseReferral.referral_status == "ready_for_matching",
            )
            .values(
                referral_status="matched",
                assigned_advocate_id=advocate["advocate_user_id"],
                updated_at=func.now(),
            )
            .returning(CaseReferral.id)
        ).first()

        db.commit()

    if not updated:
        print("WARNING: Email was sent, but referral status was not updated.")
        return

    print("\nReferral email sent successfully!")
    print("Referral ID:", referral_id)
    print("Advocate:", advocate["full_name"])
    print("Advocate email:", advocate["email"])
    print("Referral status: matched")


def main():

    referral_id = 1

    # Temporary specialization for our current test case
    specialization = "Cybercrime & Technology Law"

    # 1. Retrieve referral
    referral = get_case_referral(referral_id)

    print("\n========== CASE SUMMARY ==========\n")
    print(referral["case_summary"])

    # 2. Check existing consent
    if referral["consent_status"] != "pending":
        print("\nConsent has already been decided.")
        print("Current status:", referral["consent_status"])
        return

    # 3. Find advocate before asking for consent
    advocate = get_authorized_advocate(specialization)

    print("\n========== ADVOCATE REFERRAL CONSENT ==========\n")

    print("The following information will be shared:")
    print("1. Complete AI conversation transcript")
    print("2. AI-generated case summary")
    print("\nRecipient advocate:", advocate["full_name"])
    print("Recipient email:", advocate["email"])

    print("\nYour information will NOT be shared without your consent.")

    # 4. Ask for explicit consent
    decision = input(
        "\nDo you agree to share this information? (YES/NO): "
    ).strip().lower()

    if decision == "yes":

        update_consent(referral_id, "granted")

        # 5. Verify that consent was actually saved
        updated_referral = get_case_referral(referral_id)

        if updated_referral["consent_status"] != "granted":
            print("Consent was not successfully recorded.")
            return

        print("\nConsent granted successfully.")

        # 6. Send referral email
        try:
            send_referral_to_advocate(
                referral_id=referral_id,
                specialization=specialization
            )

        except Exception as error:
            print("\nReferral email could not be sent.")
            print("Error:", error)
            print("Consent remains granted. No need to ask again.")

    elif decision == "no":

        update_consent(referral_id, "declined")
        print("\nConsent declined. No email will be sent.")

    else:
        print("\nNo decision recorded. Referral remains pending.")


if __name__ == "__main__":
    main()
