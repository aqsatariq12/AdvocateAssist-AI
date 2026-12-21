
import os
import ssl
import smtplib
import html
from io import BytesIO
from datetime import datetime

from email.message import EmailMessage
from email.utils import formataddr

from dotenv import load_dotenv
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    KeepTogether
)

load_dotenv()


def create_transcript_pdf(transcript, referral_id):

    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        title=f"Conversation Transcript - Referral {referral_id}",
        author="Advocate Assistant"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TranscriptTitle",
        parent=styles["Title"],
        fontSize=19,
        leading=24,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "TranscriptSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=18
    )

    message_style = ParagraphStyle(
        "MessageHeading",
        parent=styles["Heading3"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=5
    )

    content_style = ParagraphStyle(
        "MessageContent",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        alignment=TA_LEFT,
        spaceAfter=8,
        wordWrap="CJK"
    )

    story = []

    story.append(Paragraph("ADVOCATE ASSISTANT", title_style))
    story.append(
        Paragraph(
            f"Complete Conversation Transcript | Referral #{referral_id}",
            subtitle_style
        )
    )

    story.append(Paragraph(
        "<b>CONFIDENTIAL</b> - Intended only for the authorized advocate.",
        styles["Normal"]
    ))

    story.append(Spacer(1, 12))

    # Keep every message in its original order.
    messages = transcript.split("\nMessage ")

    for index, message in enumerate(messages):

        if not message.strip():
            continue

        lines = message.split("\n", 1)

        heading = lines[0].strip()
        content = lines[1] if len(lines) > 1 else ""

        safe_heading = html.escape(heading)
        safe_content = html.escape(content).replace("\n", "<br/>")

        story.append(
            Paragraph(safe_heading, message_style)
        )

        story.append(
            Paragraph(safe_content or "No text content.", content_style)
        )

        story.append(Spacer(1, 5))

    def add_page_number(canvas, doc):
        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            20 * mm,
            12 * mm,
            "Advocate Assistant | Confidential"
        )

        canvas.drawRightString(
            A4[0] - 20 * mm,
            12 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()


def send_referral_email(
    advocate_email: str,
    case_summary: str,
    transcript: str,
    referral_id: int
):

    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SMTP_SENDER_EMAIL")
    sender_password = os.getenv("SMTP_PASSWORD")

    if not all([
        smtp_host,
        sender_email,
        sender_password,
        advocate_email
    ]):
        raise ValueError("Missing SMTP configuration.")

    # Generate complete transcript PDF
    pdf_content = create_transcript_pdf(
        transcript=transcript,
        referral_id=referral_id
    )

    # Escape HTML to safely display the AI-generated summary
    safe_summary = html.escape(case_summary)
    summary_html = safe_summary.replace("\n", "<br/>")

    message = EmailMessage()

    message["From"] = formataddr(
        ("Advocate Assistant", sender_email)
    )

    message["To"] = advocate_email

    message["Subject"] = (
        f"New Legal Case Referral - #{referral_id}"
    )

    # Plain-text fallback
    message.set_content(
        f"""
Dear Advocate,

A new legal case referral has been assigned to you.

Referral ID: {referral_id}

CASE SUMMARY:

{case_summary}

The complete conversation transcript is attached as a PDF.

CONFIDENTIAL: This information is intended only for the authorized recipient.

Regards,
Advocate Assistant
"""
    )

    # Professional HTML email
    message.add_alternative(
        f"""
        <!DOCTYPE html>
        <html>
        <body style="margin:0; padding:25px; background-color:#f3f5f8;
                     font-family:Arial,sans-serif; color:#263445;">

          <div style="max-width:680px; margin:auto;
                      background:#ffffff; border-radius:8px;
                      overflow:hidden;">

            <div style="background:#17365D; color:white;
                        padding:25px 30px;">

              <h2 style="margin:0; letter-spacing:1px;">
                ADVOCATE ASSISTANT
              </h2>

              <p style="margin:8px 0 0; color:#dbe7f5;">
                Legal Referral Notification
              </p>
            </div>

            <div style="padding:30px;">

              <p style="color:#16845b; font-weight:bold;">
                NEW LEGAL CASE REFERRAL
              </p>

              <h2 style="color:#17365D;">
                Referral #{referral_id}
              </h2>

              <p>Dear Advocate,</p>

              <p>
                A new legal case referral has been assigned to you
                for review.
              </p>

              <hr style="border:0; border-top:1px solid #e5e9ef;
                         margin:25px 0;">

              <h3 style="color:#17365D;">Case Summary</h3>

              <div style="background:#f7f9fc; padding:20px;
                          border-radius:6px; line-height:1.7;
                          font-size:14px;">

                {summary_html}

              </div>

              <h3 style="color:#17365D; margin-top:28px;">
                Attached Document
              </h3>

              <div style="padding:15px; background:#f7f9fc;
                          border-radius:6px;">

                <strong>Complete Conversation Transcript.pdf</strong>

                <p style="font-size:13px; color:#64748b; margin-bottom:0;">
                  Full user-assistant conversation in chronological order.
                </p>

              </div>

              <p style="margin-top:25px; line-height:1.6;">
                Please review the case information and submit your
                consultation offer through the Advocate Assistant platform.
              </p>

              <p>Regards,<br><strong>Advocate Assistant</strong></p>

            </div>

            <div style="background:#f3f5f8; padding:20px 30px;
                        font-size:11px; color:#64748b; line-height:1.6;">

              CONFIDENTIAL: This email and its attachment contain
              private legal information intended only for the authorized
              recipient. Unauthorized access or disclosure is prohibited.

            </div>

          </div>

        </body>
        </html>
        """,
        subtype="html"
    )

    # Attach complete transcript PDF
    message.add_attachment(
        pdf_content,
        maintype="application",
        subtype="pdf",
        filename=f"Referral_{referral_id}_Conversation_Transcript.pdf"
    )

    # Send email
    with smtplib.SMTP(smtp_host, smtp_port) as server:

        server.starttls(context=ssl.create_default_context())

        server.login(sender_email, sender_password)

        server.send_message(message)

    print("\nProfessional referral email sent successfully!")
    print("Recipient:", advocate_email)
    print("Attachment: Complete conversation transcript PDF")