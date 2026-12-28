SENT = []
FAIL = {"on": False}


def send_referral_email(advocate_email, case_summary, transcript, referral_id):
    if FAIL["on"]:
        raise RuntimeError("SMTP down")
    SENT.append({"to": advocate_email, "summary": case_summary,
                 "transcript": transcript, "referral_id": referral_id})
