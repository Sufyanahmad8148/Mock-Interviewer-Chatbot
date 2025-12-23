import streamlit as st
import os
import requests

# Page Config
st.set_page_config(page_title="Mr. Sufyan - AI Interviewer", page_icon="👔")

# --- SIDEBAR CONFIGURATION ---
st.sidebar.title("⚙️ Interview Settings")
st.sidebar.markdown("Configure your session with **Mr. Sufyan**.")

# REQUIRED UI ELEMENT: Dropdown
interview_mode = st.sidebar.selectbox(
    "Select Interview Mode:",
    ["Behavioral (Soft Skills)", "Technical (Coding/Logic)", "Stress Test (Hard)"]
)

# Button to clear chat
if st.sidebar.button("End Interview / Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# --- API SETUP ---
# We get the key from Streamlit Secrets (configured later on the cloud)
try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except:
    # Fallback for local testing if secrets.toml isn't set up
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.3-70b-versatile"

# --- MAIN CHAT LOGIC ---
st.title("👔 Mr. Sufyan: The AI Recruiter")
st.markdown("I am here to conduct a realistic job interview. Please introduce yourself to begin.")

# Initialize Chat History in Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- FUNCTION TO GET RESPONSE ---
def get_groq_response(user_input, history, mode):
    # 1. Custom System Prompt (Mr. Sufyan)
    base_prompt = (
        "I am 'Mr. Sufyan', a senior Talent Acquisition Manager. "
        "I am professional, strict, and detail-oriented. "
        "I conduct realistic job interviews. I ask one question at a time. "
        "I wait for the candidate's answer, then critique it briefly before asking the next question."
    )
    
    # 2. Mode Logic
    if mode == "Behavioral (Soft Skills)":
        mode_instruction = " I will focus on STAR method questions (Conflict, Leadership)."
    elif mode == "Technical (Coding/Logic)":
        mode_instruction = " I will ask strict technical questions (Python, System Design)."
    elif mode == "Stress Test (Hard)":
        mode_instruction = " I will be skeptical. I will challenge the candidate and interrupt if they are vague."
    else:
        mode_instruction = " I will keep it general."

    full_system_prompt = base_prompt + mode_instruction

    # Prepare Messages
    messages = [{"role": "system", "content": full_system_prompt}]
    messages.extend(history) # Add previous history
    messages.append({"role": "user", "content": user_input})

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.6
    }

    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=payload)
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            return f"Error: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Connection Error: {str(e)}"

# --- USER INPUT HANDLING ---
if prompt := st.chat_input("Type your answer here..."):
    # 1. Add User Message to State
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Get Bot Response
    with st.chat_message("assistant"):
        with st.spinner("Mr. Sufyan is reviewing your answer..."):
            response = get_groq_response(prompt, st.session_state.messages, interview_mode)
            st.markdown(response)
    
    # 3. Add Bot Message to State
    st.session_state.messages.append({"role": "assistant", "content": response})