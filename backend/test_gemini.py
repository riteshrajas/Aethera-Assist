"""
Diagnostic Script - Verify Gemini Connection
"""
import os
import asyncio
from dotenv import load_dotenv
from google import genai

# Load env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
print(f"🔑 API Key found: {'Yes' if api_key else 'NO'}")

if not api_key:
    print("❌ ERROR: GEMINI_API_KEY is missing in .env")
    exit(1)

async def test_gemini():
    print("\n🤖 Testing Gemini Connection...")
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents="Hello, are you working?"
        )
        print(f"✅ Gemini Response: {response.text}")
        return True
    except Exception as e:
        print(f"❌ Gemini Error: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_gemini())
