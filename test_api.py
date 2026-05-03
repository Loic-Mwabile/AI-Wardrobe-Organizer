from google import genai
from google.genai import types

client = genai.Client(api_key="REDACTED")

response = client.models.generate_content(
    model="gemini-2.5-flash",
    config=types.GenerateContentConfig(
        system_instruction="You are a helpful wardrobe assistant.",
        temperature=0.7,
        top_p=0.9,
        max_output_tokens=800
    ),
    contents="Suggest a casual outfit for a sunny day"
)

print(response.text)