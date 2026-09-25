"""
Email Dispatch Tool for KIRA.
Provides automated email composition, formatting, and live SMTP transmission
or safe sandbox preview staging when credentials are not configured.
"""

import asyncio
from datetime import datetime, timezone
from email.message import EmailMessage
import logging
from pathlib import Path
import smtplib
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, Field, field_validator

from backend.app.core.config import settings
from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool

logger = logging.getLogger("kira.tools.email")


class EmailInput(BaseModel):
    to_email: str = Field(..., description="Recipient email address (e.g. user@example.com)")
    subject: str = Field(..., description="Subject line of the email")
    body: str = Field(..., description="Content of the email message (supports Markdown and plain text)")
    cc: Optional[List[str]] = Field(default=None, description="Optional CC recipient email addresses")
    send_mode: Optional[str] = Field(
        default="auto",
        description="'auto' (uses live SMTP if configured, sandbox otherwise), 'live', or 'sandbox_preview'",
    )

    @field_validator("to_email")
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        clean = v.strip()
        if "@" not in clean or "." not in clean.split("@")[-1]:
            raise ValueError(f"Invalid email address format: '{v}'")
        return clean


class EmailTool(BaseTool):
    name = "email_tool"
    description = (
        "Drafts, formats, and transmits emails to specified recipients via SMTP. "
        "Supports live sending or safe sandbox staging with preview artifacts."
    )
    category = ToolCategory.EXTERNAL
    risk_level = ActionRiskLevel.EXTERNAL_ACTION
    timeout_seconds = 25
    input_model = EmailInput

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        to_email = params["to_email"]
        subject = params["subject"]
        body = params["body"]
        cc = params.get("cc") or []
        send_mode = params.get("send_mode", "auto")

        msg_id = f"kira-{uuid.uuid4().hex[:12]}@local"
        now_iso = datetime.now(timezone.utc).isoformat()

        # Build RFC-5322 MIME message
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM or "kira-agent@localhost"
        msg["To"] = to_email
        if cc:
            msg["Cc"] = ", ".join(cc)
        msg["Message-ID"] = f"<{msg_id}>"
        msg["Date"] = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
        msg.set_content(body)

        # Check if live SMTP should be attempted
        has_smtp_creds = bool(settings.SMTP_HOST and settings.SMTP_USER)
        should_send_live = (send_mode == "live") or (send_mode == "auto" and has_smtp_creds)

        if should_send_live and has_smtp_creds:
            try:
                await asyncio.to_thread(self._send_smtp, msg, to_email, cc)
                status_label = "sent_live"
                note = f"Email successfully dispatched via SMTP server {settings.SMTP_HOST}:{settings.SMTP_PORT}."
            except Exception as exc:
                logger.error(f"Live SMTP dispatch failed: {exc}. Falling back to sandbox preview.", exc_info=True)
                status_label = "smtp_fallback_staged"
                note = f"Live SMTP failed ({exc}); email safely saved to preview artifact."
        else:
            status_label = "staged_sandbox"
            note = (
                "Email generated and staged in Safe Sandbox. "
                "Configure SMTP_HOST and SMTP_USER in .env for live internet transmission."
            )

        # Save HTML/EML preview artifact into artifacts directory
        artifact_filename = f"email_{task_id[:8]}_{uuid.uuid4().hex[:6]}.html"
        artifact_path = settings.artifacts_dir / artifact_filename
        html_preview = self._generate_html_preview(
            subject=subject,
            to_email=to_email,
            cc=cc,
            body=body,
            status_label=status_label,
            msg_id=msg_id,
            timestamp=now_iso,
        )
        artifact_path.write_text(html_preview, encoding="utf-8")

        output = {
            "status": status_label,
            "recipient": to_email,
            "cc": cc,
            "subject": subject,
            "body_snippet": body[:200] + ("..." if len(body) > 200 else ""),
            "message_id": msg_id,
            "preview_artifact": str(artifact_filename),
            "sent_at": now_iso,
            "note": note,
        }

        evidence = [
            {
                "source_type": "email",
                "title": f"Email Record: {subject}",
                "snippet": f"Recipient: {to_email} | Subject: {subject} | Mode: {status_label}",
                "confidence_score": 1.0,
            }
        ]

        return ToolResultSchema(
            tool_name=self.name,
            status="success",
            output=output,
            evidence_extracted=evidence,
        )

    def _send_smtp(self, msg: EmailMessage, to_email: str, cc: List[str]) -> None:
        """Synchronous SMTP worker invoked via asyncio.to_thread."""
        recipients = [to_email] + cc
        port = settings.SMTP_PORT or 587

        if port == 465:
            server = smtplib.SMTP_SSL(settings.SMTP_HOST, port, timeout=15)
        else:
            server = smtplib.SMTP(settings.SMTP_HOST, port, timeout=15)
            if settings.SMTP_USE_TLS:
                server.starttls()

        try:
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg, to_addrs=recipients)
        finally:
            try:
                server.quit()
            except Exception:
                pass

    def _generate_html_preview(
        self,
        subject: str,
        to_email: str,
        cc: List[str],
        body: str,
        status_label: str,
        msg_id: str,
        timestamp: str,
    ) -> str:
        """Renders a sleek HTML preview document for the generated email."""
        cc_html = f"<div><strong>CC:</strong> {', '.join(cc)}</div>" if cc else ""
        escaped_body = body.replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")

        badge_color = "#10b981" if "live" in status_label else "#6366f1"
        badge_text = "LIVE DISPATCHED" if "live" in status_label else "STAGED SANDBOX"

        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{subject}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #090d16; color: #f4f4f5; margin: 0; padding: 24px; }}
        .email-container {{ max-width: 680px; margin: 0 auto; background: #121826; border: 1px solid #1f293d; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
        .header {{ padding: 20px 24px; border-bottom: 1px solid #1f293d; background: #161f33; }}
        .badge {{ display: inline-block; padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 600; font-family: monospace; background: {badge_color}22; color: {badge_color}; border: 1px solid {badge_color}55; margin-bottom: 8px; }}
        .meta {{ font-size: 13px; color: #94a3b8; line-height: 1.6; margin-top: 6px; }}
        .meta strong {{ color: #e2e8f0; }}
        .subject {{ font-size: 18px; font-weight: 700; color: #ffffff; margin: 8px 0 0 0; }}
        .body {{ padding: 24px; font-size: 14px; line-height: 1.7; color: #cbd5e1; white-space: pre-wrap; }}
        .footer {{ padding: 14px 24px; background: #0c111d; border-top: 1px solid #1f293d; font-size: 11px; font-family: monospace; color: #64748b; text-align: right; }}
    </style>
</head>
<body>
    <div class="email-container">
        <div class="header">
            <span class="badge">{badge_text}</span>
            <h2 class="subject">{subject}</h2>
            <div class="meta">
                <div><strong>To:</strong> {to_email}</div>
                {cc_html}
                <div><strong>Date:</strong> {timestamp}</div>
            </div>
        </div>
        <div class="body">{escaped_body}</div>
        <div class="footer">KIRA Task Agent &bull; Message ID: {msg_id}</div>
    </div>
</body>
</html>"""
