"""
PhysiqueDB — Console Email Adapter

A simple implementation of EmailPort that logs email content to the console.
Useful for local development and testing without a real mail provider.
"""

from __future__ import annotations

import logging
from typing import override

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
        Subject: Completa la tua registrazione su PhysiqueDB
        Body:
        Grazie per aver completato il quiz!
        Per salvare il tuo risultato e attivare il tuo account,
        clicca sul link qui sotto e imposta la tua password:

        {verification_url}
        ---------------------------------------------------------
        """
        logger.info(msg)
        print(msg)  # Ensure it shows up in standard output
