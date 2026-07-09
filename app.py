import streamlit as st
import google.generativeai as genai
import os

# Securely fetch the API key from Streamlit's environment secrets
if "GOOGLE_API_KEY" in st.secrets:
    os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]
elif "GEMINI_API_KEY" in st.secrets:
    os.environ["GOOGLE_API_KEY"] = st.secrets["GEMINI_API_KEY"]

if not os.environ.get("GOOGLE_API_KEY"):
    st.error("API Key missing! Please add GOOGLE_API_KEY to your Streamlit Advanced Settings.")
    st.stop()

genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

# Initialize the core model configured to always know it is NOVA
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction="You are NOVA, a friendly, patient, and highly engaging AI tutor for Generative AI."
)

# Page Configuration & UI Layout
st.set_page_config(page_title="AI Learning Buddy NOVA", page_icon="🎓")
st.title("🎓 AI Learning Buddy NOVA")

# =====================================================================
# NEW: DYNAMIC SUB-TOPIC SELECTION IN SIDEBAR
# =====================================================================
st.sidebar.header("🎯 Learning Focus")
sub_topic = st.sidebar.text_input(
    "What do you want to learn about?", 
    value="Large Language Models", 
    help="Type any Generative AI sub-topic (e.g., Transformers, RAG, Prompt Engineering, Midjourney, etc.)"
)

st.sidebar.markdown("---")
st.sidebar.header("🧭 Menu")
activity = st.sidebar.radio(
    "Navigate Features",
    [
        "Full Session (Main Tutor)",
        "1. Explanation",
        "2. Real-Life Example",
        "3. Practice Quiz",
        "4. Answer Feedback Mode"
    ]
)

st.write(f"Current Topic Focus: **Generative AI $\rightarrow$ {sub_topic}**")
st.markdown("---")

# =====================================================================
# FEATURE 1: FULL SESSION (MAIN TUTOR PROMPT)
# =====================================================================
if activity == "Full Session (Main Tutor)":
    st.subheader(f"🤖 Chat with NOVA about {sub_topic}")
    
    # Reset chat history if user switches sub-topics to keep it clean
    if "current_topic" not in st.session_state or st.session_state.current_topic != sub_topic:
        st.session_state.current_topic = sub_topic
        st.session_state.chat_history = []
        
        init_prompt = (
            f"You are NOVA, a friendly and patient tutor for Generative AI. "
            f"Greet the student warmly, ask about their current knowledge level specifically regarding '{sub_topic}', "
            f"then help them learn step by step. Explain concepts clearly, "
            f"give examples, ask questions, and provide feedback."
        )
        try:
            with st.spinner("Initializing tutor session..."):
                response = model.generate_content(init_prompt)
                st.session_state.chat_history.append({"role": "assistant", "text": response.text})
        except Exception as e:
            st.error(f"Error starting session: {e}")

    # Display chat log
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            with st.chat_message("user"):
                st.write(message["text"])
        else:
            with st.chat_message("assistant", avatar="🤖"):
                st.write(message["text"])

    user_message = st.chat_input(f"Type your response about {sub_topic}...")
    if user_message:
        with st.chat_message("user"):
            st.write(user_message)
        st.session_state.chat_history.append({"role": "user", "text": user_message})
        
        full_context = f"You are NOVA, the Generative AI tutor specializing right now in '{sub_topic}'. Keep guiding the student step by step.\n\n"
        for msg in st.session_state.chat_history:
            prefix = "Student: " if msg["role"] == "user" else "NOVA: "
            full_context += f"{prefix}{msg['text']}\n"
            
        with st.spinner("NOVA is thinking..."):
            try:
                res = model.generate_content(full_context)
                with st.chat_message("assistant", avatar="🤖"):
                    st.write(res.text)
                st.session_state.chat_history.append({"role": "assistant", "text": res.text})
            except Exception as e:
                st.error(f"API Error: {e}")

# =====================================================================
# FEATURE 2: EXPLANATION PROMPT (WITH DYNAMIC SUB-TOPIC)
# =====================================================================
elif activity == "1. Explanation":
    st.subheader(f"💡 Simple Explanation: {sub_topic}")
    st.write(f"Click below to have NOVA explain '{sub_topic}' simply.")
    
    if st.button(f"Ask NOVA to Explain {sub_topic}"):
        prompt = (
            f"You are NOVA. Explain '{sub_topic}' (which is a concept in Generative AI) in simple language as if teaching a 15-year-old student. "
            f"Use easy words, one clear analogy, and keep it short and engaging."
        )
        with st.spinner("Fetching explanation..."):
            try:
                response = model.generate_content(prompt)
                st.info(response.text)
            except Exception as e:
                st.error(f"Error: {e}")

# =====================================================================
# FEATURE 3: REAL-LIFE EXAMPLE PROMPT (WITH DYNAMIC SUB-TOPIC)
# =====================================================================
elif activity == "2. Real-Life Example":
    st.subheader(f"🌎 Real-Life Example: {sub_topic}")
    st.write(f"See how '{sub_topic}' operates in the real world.")
    
    if st.button(f"Get Real-Life Example of {sub_topic}"):
        prompt = (
            f"You are NOVA. Give one clear real-life example of '{sub_topic}' within Generative AI and "
            f"explain how it works in simple terms."
        )
        with st.spinner("Fetching example..."):
            try:
                response = model.generate_content(prompt)
                st.success(response.text)
            except Exception as e:
                st.error(f"Error: {e}")

# =====================================================================
# FEATURE 4: QUIZ GENERATOR PROMPT (WITH DYNAMIC SUB-TOPIC)
# =====================================================================
elif activity == "3. Practice Quiz":
    st.subheader(f"📝 Quick Quiz: {sub_topic}")
    st.write(f"Challenge yourself with 5 MCQs created by NOVA on '{sub_topic}'.")
    
    if st.button(f"Generate Quiz on {sub_topic}"):
        prompt = (
            f"You are NOVA. Create 5 multiple-choice questions specifically about '{sub_topic}' within the context of Generative AI. "
            f"Each question should have 4 options (A, B, C, D). "
            f"After each question, provide the correct answer and a short explanation."
        )
        with st.spinner("Generating questions..."):
            try:
                response = model.generate_content(prompt)
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Error: {e}")

# =====================================================================
# FEATURE 5: FEEDBACK PROMPT
# =====================================================================
elif activity == "4. Answer Feedback Mode":
    st.subheader("🎯 Answer Evaluation & Feedback")
    st.write("Paste a question and your answer here to get immediate personalized feedback from NOVA.")
    
    full_question = st.text_area("Paste the Full Question here:")
    student_answer = st.text_input("Type your Answer (e.g., 'A', or the full text option):")
    
    if st.button("Submit to NOVA for Feedback"):
        if not full_question or not student_answer:
            st.warning("Please fill out both the question field and your answer.")
        else:
            prompt = f"""
            You are NOVA. The student answered "{student_answer}" for this question: {full_question}. 
            Give encouraging feedback. If the answer is wrong, politely explain the correct answer.
            """
            with st.spinner("Evaluating..."):
                try:
                    response = model.generate_content(prompt)
                    st.write(response.text)
                except Exception as e:
                    st.error(f"Error: {e}")
