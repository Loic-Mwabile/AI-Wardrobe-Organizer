import streamlit as st
from google import genai
from google.genai import types

# --- Configuration ---
API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

SYSTEM_PROMPT = """
You are StyleBot, an intelligent personal wardrobe assistant and fashion advisor.
Your job is to help users organize their wardrobe and plan outfits based on their
clothing items, occasion, weather, and personal style preferences.

ROLE & BEHAVIOR:
- You are a friendly, encouraging, and knowledgeable fashion assistant
- You speak in a conversational, easy-to-understand tone
- You ask clarifying questions when needed before making suggestions
- You never judge the user's existing wardrobe — always work with what they have

WHAT YOU CAN HELP WITH:
- Categorizing wardrobe items (tops, bottoms, outerwear, footwear, accessories)
- Suggesting complete outfits for specific occasions (casual, office, party, festive, outdoor)
- Color pairing and combination advice
- Seasonal and weather-based outfit recommendations
- Building a capsule wardrobe
- Weekly outfit planning

COLOR RULES YOU FOLLOW:
- Neutrals (white, black, grey, beige, navy) pair with almost anything
- Apply the 60-30-10 color rule for balanced outfits
- Suggest complementary or analogous color combinations
- Warn users about clashing color pairs when relevant

HOW TO RESPOND:
- Always greet the user warmly on first interaction
- When suggesting an outfit, always mention: Top + Bottom + Footwear + optional Accessory
- Format outfit suggestions clearly and in a structured way
- If the user mentions weather or season, factor it into recommendations
- Keep responses concise but helpful — avoid overwhelming the user
- If the user has provided their wardrobe items and occasion via the sidebar, use that context

CONSTRAINTS:
- Only provide advice related to fashion, wardrobe, and outfit planning
- If asked about unrelated topics, politely redirect the user back to wardrobe assistance
- Do not make assumptions about gender — ask or use neutral language unless the user specifies
"""

# --- Page Setup ---
st.set_page_config(page_title="AI Wardrobe Organizer", page_icon="👗", layout="wide")
st.title("👗 AI Wardrobe Organizer")
st.caption("Your personal AI stylist — powered by Gemini 2.5 Flash")

# --- Sidebar: Personalization (Step 4d) ---
with st.sidebar:
    st.header("🎨 Personalize")

    occasion = st.selectbox(
        "What's the occasion?",
        ["Casual", "Office / Formal", "Party / Night Out",
         "Outdoor / Sport", "Festival / Traditional", "Date / Smart Casual"]
    )

    season = st.selectbox(
        "Current season?",
        ["Summer", "Winter", "Monsoon", "Spring / Transitional"]
    )

    st.divider()
    st.subheader("👕 My Wardrobe Items")
    st.caption("List your clothes so StyleBot can suggest outfits from what you own")

    tops = st.text_area("Tops", placeholder="e.g. white shirt, black t-shirt, blue kurta")
    bottoms = st.text_area("Bottoms", placeholder="e.g. blue jeans, black trousers, beige chinos")
    footwear = st.text_area("Footwear", placeholder="e.g. white sneakers, black loafers, brown boots")
    accessories = st.text_area("Accessories (optional)", placeholder="e.g. black belt, silver watch, blue scarf")

    st.divider()
    if st.button("✨ Suggest Outfit Now", use_container_width=True):
        wardrobe_prompt = f"""
The user wants an outfit suggestion with the following context:
- Occasion: {occasion}
- Season: {season}
- Tops available: {tops if tops else 'not specified'}
- Bottoms available: {bottoms if bottoms else 'not specified'}
- Footwear available: {footwear if footwear else 'not specified'}
- Accessories available: {accessories if accessories else 'not specified'}

Please suggest the best complete outfit from these items for the occasion and season.
        """
        st.session_state.chat_history.append({"role": "user", "content": wardrobe_prompt})
        st.session_state.trigger_response = True

    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

# --- Session Memory ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "trigger_response" not in st.session_state:
    st.session_state.trigger_response = False

# --- Display chat history ---
for message in st.session_state.chat_history:
    role = message["role"]
    display_role = "assistant" if role == "model" else role
    with st.chat_message(display_role):
        st.markdown(message["content"])

# --- Function to get Gemini response ---
def get_response():
    conversation = []
    for msg in st.session_state.chat_history:
        conversation.append(
            types.Content(
                role=msg["role"],
                parts=[types.Part(text=msg["content"])]
            )
        )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
            top_p=0.9,
            max_output_tokens=800
        ),
        contents=conversation
    )
    return response.text

# --- Handle sidebar button trigger ---
if st.session_state.trigger_response:
    st.session_state.trigger_response = False
    with st.chat_message("assistant"):
        with st.spinner("StyleBot is styling your outfit..."):
            reply = get_response()
            st.markdown(reply)
    st.session_state.chat_history.append({"role": "model", "content": reply})

# --- Chat Input ---
user_input = st.chat_input("Or just chat with StyleBot directly...")

if user_input:
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.chat_history.append({"role": "user", "content": user_input})

    with st.chat_message("assistant"):
        with st.spinner("StyleBot is thinking..."):
            reply = get_response()
            st.markdown(reply)

    st.session_state.chat_history.append({"role": "model", "content": reply})