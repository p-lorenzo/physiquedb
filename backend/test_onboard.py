import asyncio
from io import BytesIO

import httpx


async def main():
    async with httpx.AsyncClient() as client:
        # Create dummy image
        img_bytes = b"fake image content"
        files = {"image": ("test.jpg", img_bytes, "image/jpeg")}
        data = {
            "email": "testuser@example.com",
            "age": "25",
            "gender": "male",
            "height": "175",
            "weight": "75",
            "muscle_tier": "intermediate",
        }
        res = await client.post(
            "http://127.0.0.1:8000/api/quiz/onboarding", data=data, files=files
        )
        print("Onboarding Status:", res.status_code)
        resp_data = res.json()
        print("Onboarding Response:", resp_data)

        image_id = resp_data.get("image_id")
        if image_id:
            res_cat = await client.get(
                f"http://127.0.0.1:8000/api/quiz/{image_id}/catalog"
            )
            print("Catalog Status:", res_cat.status_code)
            print("Catalog Length:", len(res_cat.json()))


asyncio.run(main())
