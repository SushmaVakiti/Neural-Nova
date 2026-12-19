
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Return 3 short bullet points for triaging a support ticket.",
)
print(response.text)