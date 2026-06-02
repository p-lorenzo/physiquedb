import asyncio
import httpx
import sys

async def main():
    async with httpx.AsyncClient() as client:
        # Assuming the API is running locally
        res = await client.get("http://127.0.0.1:8000/api/quiz/91a9b892-6712-4000-a55e-5c4a5d5e55c7/catalog")
        print("Status:", res.status_code)
        print("Body:", res.text)

asyncio.run(main())
