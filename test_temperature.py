from google import genai
from google.genai import types

client = genai.Client(api_key="REDACTED")

prompt = "Suggest an outfit for a casual Sunday"

for temp in [0.2, 0.7, 0.9]:
    print(f"\n{'='*50}")
    print(f"TEMPERATURE: {temp}")
    print('='*50)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction="You are a wardrobe assistant.",
            temperature=temp,
            top_p=0.9,
            max_output_tokens=300
        ),
        contents=prompt
    )
    print(response.text)