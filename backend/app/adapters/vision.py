"""
PhysiqueDB — Vision Adapters

Supports Cloudflare Workers AI (for Staging/Render) and Ollama (for Local).
"""

import base64
import logging
import os
from typing import override

import aiohttp
import ollama

from app.domain.ports import ImageAnalysisPort

logger = logging.getLogger(__name__)

# ── Cloudflare Configuration ──────────────────────────────────
CF_ACCOUNT_ID = os.getenv("CF_ACCOUNT_ID")
CF_API_TOKEN = os.getenv("CF_API_TOKEN")
# Upgrading to LLaVA for better accuracy (matches local LLaVA quality)
CF_VISION_MODEL = "@cf/llava-hf/llava-1.5-7b-hf"


class CloudflareVisionAdapter(ImageAnalysisPort):
    """
    Adapter that uses Cloudflare Workers AI for image analysis.
    Ideal for serverless/constrained environments like Render.
    """

    @override
    async def validate_physique_image(self, file_data: bytes) -> tuple[bool, str]:
        if not CF_ACCOUNT_ID or not CF_API_TOKEN:
            logger.error("Cloudflare credentials missing for Workers AI")
            return False, "Validation service misconfigured (Cloudflare)"

        url = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCOUNT_ID}/ai/run/{CF_VISION_MODEL}"
        headers = {"Authorization": f"Bearer {CF_API_TOKEN}"}

        prompt = (
            "You are a strict content moderator for a fitness app. Analyze the image and answer YES or NO based on these rules:\n"
            "1. The image MUST depict a human being (photorealistic AI-generated humans are fully ACCEPTABLE).\n"
            "2. The human MUST have an EXPOSED STOMACH/MIDSECTION.\n"
            "   - For a man: He must be completely shirtless.\n"
            "   - For a woman: She must be wearing a sports bra, bikini top, or crop top that leaves the stomach/midsection completely exposed.\n"
            "3. If the stomach is covered by a t-shirt, dress, or sweater, answer NO.\n"
            "4. If the image is not a human, answer NO.\n\n"
            "If the stomach/midsection is clearly exposed, you MUST answer YES. Do NOT answer NO if the stomach is exposed.\n"
            "Format your answer EXACTLY as: 'YES: <reason>' or 'NO: <reason>'."
        )

        try:
            async with aiohttp.ClientSession() as session:
                payload = {"image": list(file_data), "prompt": prompt}

                async with session.post(url, headers=headers, json=payload) as resp:
                    if resp.status != 200:
                        err_text = await resp.text()
                        logger.error("Cloudflare AI error: %s", err_text)
                        return False, "Validation service unavailable"

                    result = await resp.json()
                    res_obj = result.get("result", {})
                    # Ensure we handle both potential response keys and strip whitespace
                    raw_text = res_obj.get("description", "") or res_obj.get(
                        "answer", ""
                    )
                    text_response = raw_text.strip().upper()

                    logger.info("Cloudflare AI raw response: [%s]", text_response)
                    is_valid = text_response.startswith("YES")
                    return is_valid, text_response

        except Exception as e:
            logger.error("Error calling Cloudflare Workers AI: %s", str(e))
            return False, "Validation error (CF)"


class OllamaVisionAdapter(ImageAnalysisPort):
    """
    Adapter that uses a local Ollama instance to analyze images.
    """

    def __init__(self):
        host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.client = ollama.AsyncClient(host=host)
        self.model = os.getenv(
            "OLLAMA_MODEL", "llava"
        )  # Default to llava for precision

    @override
    async def validate_physique_image(self, file_data: bytes) -> tuple[bool, str]:
        prompt = (
            "You are a strict content moderator for a fitness app. Analyze the image and answer YES or NO based on these rules:\n"
            "1. The image MUST depict a human being (photorealistic AI-generated humans are fully ACCEPTABLE).\n"
            "2. The human MUST have an EXPOSED STOMACH/MIDSECTION.\n"
            "   - For a man: He must be completely shirtless.\n"
            "   - For a woman: She must be wearing a sports bra, bikini top, or crop top that leaves the stomach/midsection completely exposed.\n"
            "3. If the stomach is covered by a t-shirt, dress, or sweater, answer NO.\n"
            "4. If the image is not a human, answer NO.\n\n"
            "If the stomach/midsection is clearly exposed, you MUST answer YES. Do NOT answer NO if the stomach is exposed.\n"
            "Format your answer EXACTLY as: 'YES: <reason>' or 'NO: <reason>'."
        )

        try:
            response = await self.client.generate(
                model=self.model, prompt=prompt, images=[file_data], stream=False
            )
            text_response = response["response"].strip().upper()
            logger.info("Ollama vision raw response: [%s]", text_response)

            is_valid = text_response.startswith("YES")
            return is_valid, text_response

        except Exception as e:
            logger.error("Error during Ollama inference: %s", str(e))
            return False, "Ollama validation failed"
