"""Tests the same service layer the Streamlit pages use (frontend/services -> backend/services -> ORM)."""
import pytest

from services import (admin_service, auth_service, chat_service, referral_service,
                      summary_service)
from services.errors import ServiceError
from tests.conftest import make_user


def chat(uid, message, chat_id=None):
    chat_id = chat_id or chat_service.create_conversation(uid, message)
    text = "".join(chat_service.stream_reply(uid, chat_id, message))
    return chat_id, text


def case_for(uid):
    chat_id, _ = chat(uid, "My relative occupies my inherited land")
    return chat_id, summary_service.generate_summary(uid, chat_id)


def login(email):
    return auth_service.authenticate(email, "Password123")["id"]


# ------------------------------------------------------------------ accounts
def test_signup_login_validation():
    auth_service.register_client("Ali Khan", "Ali@Test.com", "Password123", "Password123")
    with pytest.raises(ServiceError):                                   # duplicate e-mail
        auth_service.register_client("Ali Khan", "ali@test.com", "Password123", "Password123")
    with pytest.raises(ServiceError):                                   # passwords differ
        auth_service.register_client("Bob Khan", "bob@test.com", "Password123", "Different1")
    with pytest.raises(ServiceError):                                   # too short
        auth_service.register_client("Bob Khan", "bob@test.com", "short", "short")
    user = auth_service.authenticate("ali@test.com", "Password123")
    assert user["role"] == "client" and user["db_role"] == "user" and user["name"] == "Ali Khan"
    with pytest.raises(ServiceError):
        auth_service.authenticate("ali@test.com", "wrong-password")


def test_login_lock_after_five_failures():
    make_user("user", "throttle@test.com")
    for _ in range(5):
        with pytest.raises(ServiceError):
            auth_service.authenticate("throttle@test.com", "nope")
    with pytest.raises(ServiceError) as err:
        auth_service.authenticate("throttle@test.com", "Password123")   # locked even with right password
    assert "wait" in str(err.value).lower() or "attempt" in str(err.value).lower()


def test_roles_are_enforced():
    client_id = make_user("user", "roleclient@test.com")
    adv_id = make_user("lawyer", "rolelawyer@test.com", name="Adv R", approved=True, specialization="Tax Law")
    with pytest.raises(ServiceError):
        admin_service.stats(client_id)
    with pytest.raises(ServiceError):
        referral_service.list_for_advocate(client_id)
    with pytest.raises(ServiceError):
        chat_service.list_conversations(adv_id)


# ------------------------------------------------------------------ chat
def test_chat_isolation_and_clean_messages():
    c1, c2 = make_user("user", "c1@test.com"), make_user("user", "c2@test.com")
    chat_id, text = chat(c1, "My neighbour took my land")
    assert text == "Under Pakistani law you can file a complaint."
    msgs = chat_service.get_messages(c1, chat_id)
    assert [m["role"] for m in msgs] == ["user", "assistant"]            # the tool-call message is gone
    same, _ = chat(c1, "Can I get a stay order?", chat_id)
    assert same == chat_id and len(chat_service.list_conversations(c1)) == 1
    with pytest.raises(ServiceError):
        chat_service.get_messages(c2, chat_id)
    with pytest.raises(ServiceError):
        list(chat_service.stream_reply(c2, chat_id, "hello"))
    assert chat_service.list_conversations(c2) == []


# ------------------------------------------------------------------ referral flow
def test_full_referral_flow_with_automatic_specialization(mail):
    client = make_user("user", "flow@test.com")
    adv = make_user("lawyer", "flowadv@test.com", name="Adv Property", approved=True, specialization="Property Law")
    other = make_user("lawyer", "flowother@test.com", name="Adv Other", approved=True,
                      specialization="Cybercrime Law", license="L-other")
    chat_id, case_id = case_for(client)
    assert summary_service.generate_summary(client, chat_id) == case_id     # refresh, no duplicate
    assert len(summary_service.list_cases(client)) == 1

    # nothing is sent before consent
    assert mail.SENT == []
    early = referral_service.deliver_referral(client, case_id)
    assert early["sent"] is False and early["consent"] == "pending"
    with pytest.raises(ServiceError):                                       # consent needs a matched specialization
        referral_service.submit_decision(client, case_id, "granted")
    assert mail.SENT == []
    assert referral_service.list_for_advocate(adv) == []

    # the agent chooses the specialization on its own
    match = referral_service.match_case(client, case_id)
    assert match["specialization"] == "Property Law" and match["available"] is True
    assert summary_service.get_referral(client, case_id)["specialization"] == "Property Law"

    # another client can do nothing with this case
    intruder = make_user("user", "intruder@test.com")
    for call in (lambda: summary_service.get_referral(intruder, case_id),
                 lambda: referral_service.match_case(intruder, case_id),
                 lambda: referral_service.submit_decision(intruder, case_id, "granted")):
        with pytest.raises(ServiceError):
            call()

    # explicit consent -> exactly one e-mail, only to the matching advocate
    out = referral_service.submit_decision(client, case_id, "granted")
    assert out["consent"] == "granted" and out["sent"] is True
    assert len(mail.SENT) == 1 and mail.SENT[0]["to"] == "flowadv@test.com"
    assert "search_knowledge_base" not in mail.SENT[0]["transcript"]
    assert "Message 1 - USER" in mail.SENT[0]["transcript"]
    for _ in range(2):                                                      # no second e-mail
        try:
            referral_service.submit_decision(client, case_id, "granted")
        except ServiceError:
            pass
        referral_service.deliver_referral(client, case_id)
    assert len(mail.SENT) == 1
    assert summary_service.get_referral(client, case_id)["referral_status"] == "matched"

    # the advocate sees a clean transcript; the other advocate sees nothing
    assert [r["id"] for r in referral_service.list_for_advocate(adv)] == [case_id]
    detail = referral_service.get_for_advocate(adv, case_id)
    assert detail["transcript"] and {m["role"] for m in detail["transcript"]} <= {"user", "assistant"}
    assert "tool" not in str(detail["transcript"]).lower()
    assert referral_service.list_for_advocate(other) == []
    with pytest.raises(ServiceError):
        referral_service.get_for_advocate(other, case_id)
    with pytest.raises(ServiceError):                                       # shared chats cannot be re-summarised
        summary_service.generate_summary(client, chat_id)


def test_declined_consent_sends_nothing(mail):
    client = make_user("user", "decl@test.com")
    adv = make_user("lawyer", "decladv@test.com", name="Adv D", approved=True, license="L-decl")
    _, case_id = case_for(client)
    referral_service.match_case(client, case_id)
    out = referral_service.submit_decision(client, case_id, "declined")
    assert out["consent"] == "declined" and out["sent"] is False and mail.SENT == []
    assert referral_service.list_for_advocate(adv) == []


def test_no_matching_advocate_blocks_sharing(mail):
    from backend.core.database import SessionLocal
    from backend.models import LawyerProfile

    def set_status(status):
        with SessionLocal() as db:
            db.query(LawyerProfile).filter(LawyerProfile.specialization == "Property Law").update(
                {"verification_status": status})
            db.commit()

    client = make_user("user", "nomatch@test.com")
    set_status("pending")                  # no APPROVED property-law advocate exists right now
    try:
        _, case_id = case_for(client)
        match = referral_service.match_case(client, case_id)
        assert match["specialization"] is None and match["available"] is False
        with pytest.raises(ServiceError):
            referral_service.submit_decision(client, case_id, "granted")
        assert mail.SENT == []
    finally:
        set_status("approved")


def test_failed_email_keeps_consent_and_can_retry(mail):
    client = make_user("user", "retry@test.com")
    make_user("lawyer", "retryadv@test.com", name="Adv Retry", approved=True, license="L-retry")
    _, case_id = case_for(client)
    referral_service.match_case(client, case_id)
    mail.FAIL["on"] = True
    out = referral_service.submit_decision(client, case_id, "granted")
    assert out["consent"] == "granted" and out["sent"] is False and out["error"] and mail.SENT == []
    mail.FAIL["on"] = False
    out = referral_service.deliver_referral(client, case_id)
    assert out["sent"] is True and len(mail.SENT) == 1


# ------------------------------------------------------------------ admin
def test_advocate_approval_and_admin_rules():
    client = make_user("user", "adm_client@test.com")
    admin = make_user("admin", "admin@test.com")
    auth_service.register_advocate("New Adv", "newadv@test.com", "Password123", "Password123",
                                   "Punjab Bar", "LIC-NEW-1", "Family Law", 3)
    with pytest.raises(ServiceError):                                       # same license again
        auth_service.register_advocate("Other Adv", "x@test.com", "Password123", "Password123",
                                       "Punjab Bar", "LIC-NEW-1", "Family Law", 3)
    adv = login("newadv@test.com")
    assert auth_service.is_advocate_approved(adv) is False
    with pytest.raises(ServiceError):
        referral_service.list_for_advocate(adv)

    pending = admin_service.list_advocates(admin, "pending")
    target = next(p for p in pending if p["email"] == "newadv@test.com")
    admin_service.set_verification(admin, target["user_id"], "approved")
    assert auth_service.is_advocate_approved(adv) is True
    assert referral_service.list_for_advocate(adv) == []

    assert admin_service.stats(admin)["users"] >= 3
    for row in admin_service.list_referrals(admin):                         # status only
        assert "case_summary" not in row and "transcript" not in row
    with pytest.raises(ServiceError):
        admin_service.set_active(admin, admin, False)
    admin_service.set_active(admin, client, False)
    with pytest.raises(ServiceError):
        auth_service.authenticate("adm_client@test.com", "Password123")
