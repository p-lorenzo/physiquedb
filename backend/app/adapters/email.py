"""
PhysiqueDB — Console Email Adapter

A simple implementation of EmailPort that logs email content to the console.
Useful for local development and testing without a real mail provider.
"""

from __future__ import annotations

import asyncio
import logging
import os
from typing import override

import resend

from app.domain.ports import EmailPort

logger = logging.getLogger(__name__)


class ConsoleEmailAdapter(EmailPort):
    """
    Adapter that "sends" emails by printing them to the application logs.
    """

    @override
    async def send_verification_email(
        self, recipient_email: str, verification_token: str
    ) -> None:
        """
        Logs the verification link to the console.
        """
        # In a real scenario, this would be a frontend URL
        # For now, we just output the token
        verification_url = f"http://localhost:5173/verify?token={verification_token}"

        msg = f"""
        ---------------------------------------------------------
        [EMAIL SIMULATION]
        To: {recipient_email}
        Subject: EMAIL_VERIFICATION_SUBJECT
        Body:
        EMAIL_VERIFICATION_BODY_PART1
        EMAIL_VERIFICATION_BODY_PART2

        {verification_url}
        ---------------------------------------------------------
        """
        logger.info(msg)
        print(msg)  # Ensure it shows up in standard output

    @override
    async def send_claim_quiz_email(
        self, recipient_email: str, claim_token: str
    ) -> None:
        """
        Logs the claim quiz link to the console.
        """
        claim_url = f"http://localhost:5173/login?claim_token={claim_token}"

        msg = f"""
        ---------------------------------------------------------
        [EMAIL SIMULATION]
        To: {recipient_email}
        Subject: EMAIL_CLAIM_SUBJECT
        Body:
        EMAIL_CLAIM_BODY_PART1
        EMAIL_CLAIM_BODY_PART2

        {claim_url}
        ---------------------------------------------------------
        """
        logger.info(msg)
        print(msg)

    @override
    async def send_password_reset_email(
        self, recipient_email: str, reset_token: str
    ) -> None:
        """
        Logs the password reset link to the console.
        """
        reset_url = f"http://localhost:5173/reset-password?token={reset_token}"

        msg = f"""
        ---------------------------------------------------------
        [EMAIL SIMULATION]
        To: {recipient_email}
        Subject: EMAIL_PASSWORD_RESET_SUBJECT
        Body:
        EMAIL_PASSWORD_RESET_BODY_PART1
        EMAIL_PASSWORD_RESET_BODY_PART2

        {reset_url}
        ---------------------------------------------------------
        """
        logger.info(msg)
        print(msg)


class ResendEmailAdapter(EmailPort):
    """
    Adapter that sends emails using the Resend API.
    """

    def __init__(self) -> None:
        resend.api_key = os.getenv("RESEND_API_KEY")
        self.from_email = os.getenv("RESEND_FROM_EMAIL", "onboarding@resend.dev")
        # Usa FRONTEND_URL se disponibile, altrimenti prende il primo ALLOWED_ORIGIN
        allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173")
        fallback_url = allowed_origins.split(",")[0].strip()
        self.frontend_url = os.getenv("FRONTEND_URL", fallback_url)

    @override
    async def send_verification_email(
        self, recipient_email: str, verification_token: str
    ) -> None:
        verification_url = f"{self.frontend_url}/verify?token={verification_token}"

        def _send() -> None:
            r = resend.Emails.send(
                {
                    "from": self.from_email,
                    "to": recipient_email,
                    "subject": "Verify your email - PhysiqueDB",
                    "html": f"<p>Please verify your email by clicking the link below:</p><p><a href='{verification_url}'>Verify Email</a></p>",
                }
            )
            logger.info(f"Resend email sent: {r}")

        try:
            await asyncio.to_thread(_send)
        except Exception as e:
            logger.error(f"Failed to send verification email to {recipient_email}: {e}")

    @override
    async def send_claim_quiz_email(
        self, recipient_email: str, claim_token: str
    ) -> None:
        claim_url = f"{self.frontend_url}/login?claim_token={claim_token}"

        def _send() -> None:
            r = resend.Emails.send(
                {
                    "from": self.from_email,
                    "to": recipient_email,
                    "subject": "Claim your quiz results - PhysiqueDB",
                    "html": f"<p>Claim your quiz results by clicking the link below:</p><p><a href='{claim_url}'>Claim Quiz</a></p>",
                }
            )
            logger.info(f"Resend email sent: {r}")

        try:
            await asyncio.to_thread(_send)
        except Exception as e:
            logger.error(f"Failed to send claim quiz email to {recipient_email}: {e}")

    @override
    async def send_password_reset_email(
        self, recipient_email: str, reset_token: str
    ) -> None:
        reset_url = f"{self.frontend_url}/reset-password?token={reset_token}"

        def _send() -> None:
            r = resend.Emails.send(
                {
                    "from": self.from_email,
                    "to": recipient_email,
                    "subject": "Reset your password - PhysiqueDB",
                    "html": f"<p>You requested a password reset for PhysiqueDB.</p><p><a href='{reset_url}'>Reset Password</a></p><p>If you did not request this, you can ignore this email.</p>",
                }
            )
            logger.info(f"Resend password reset email sent: {r}")

        try:
            await asyncio.to_thread(_send)
        except Exception as e:
            logger.error(f"Failed to send password reset email to {recipient_email}: {e}")
