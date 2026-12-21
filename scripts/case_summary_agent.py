
from agent import agent, TEST_USER_ID, TEST_SESSION_ID,DB_URL
from agno.agent import Agent
from agno.models.google import Gemini
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from email_service import send_referral_email
import os

load_dotenv()
engine = create_engine(DB_URL)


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


def get_case_referral(referral_id):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    id,
                    user_id,
                    chat_session_id,
                    agno_session_id,
                    case_summary,
                    consent_status,
                    consent_scope,
                    referral_status
                FROM case_referrals
                WHERE id = :referral_id
            """),
            {"referral_id": referral_id}
        )

        referral = result.mappings().first()

    if referral is None:
        raise Exception("Referral not found.")

    return dict(referral)

def get_authorized_advocate(specialization):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    u.id AS advocate_user_id,
                    u.email,
                    lp.full_name,
                    lp.specialization
                FROM users u
                JOIN lawyer_profiles lp
                    ON lp.user_id = u.id
                WHERE u.role = 'lawyer'
                  AND u.is_active = TRUE
                  AND u.is_verified = TRUE
                  AND lp.verification_status = 'approved'
                  AND lp.specialization = :specialization
                LIMIT 1
            """),
            {"specialization": specialization}
        )

        advocate = result.mappings().first()

    if advocate is None:
        raise Exception("No authorized advocate found for this specialization.")

    return dict(advocate)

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

    transcript_lines = []

    for index, message in enumerate(messages, start=1):

        transcript_lines.append(
            f"\nMessage {index} - {message.role.upper()}"
        )

        if message.content:
            transcript_lines.append(str(message.content))

        if message.tool_calls:
            for tool_call in message.tool_calls:
                function = tool_call.get("function", {})

                transcript_lines.append(
                    "Tool call: " + str(function.get("name", "Unknown"))
                )

                transcript_lines.append(
                    "Arguments: " + str(function.get("arguments", ""))
                )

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

    with engine.begin() as connection:

        result = connection.execute(
            text("""
                UPDATE case_referrals
                SET
                    consent_status = :consent_status,
                    consent_scope = :consent_scope,
                    consented_at = CASE
                        WHEN :is_granted THEN NOW()
                        ELSE NULL
                    END,
                    referral_status = :referral_status,
                    updated_at = NOW()
                WHERE id = :referral_id
                  AND consent_status = 'pending'
                RETURNING id
            """),
            {
                "referral_id": referral_id,
                "consent_status": decision,
                "consent_scope": consent_scope,
                "is_granted": is_granted,
                "referral_status": new_referral_status
            }
        )

        updated = result.fetchone()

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
    with engine.begin() as connection:

        result = connection.execute(
            text("""
                UPDATE case_referrals
                SET
                    referral_status = 'matched',
                    updated_at = NOW()
                WHERE id = :referral_id
                  AND consent_status = 'granted'
                  AND consent_scope = 'summary_and_complete_transcript'
                  AND referral_status = 'ready_for_matching'
                RETURNING id
            """),
            {"referral_id": referral_id}
        )

        updated = result.fetchone()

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
