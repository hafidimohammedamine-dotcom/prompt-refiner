import streamlit as st
import google.generativeai as genai

# 1. App Configuration
st.set_page_config(page_title="Master Prompt Engineer", page_icon="🤖")

st.title("🤖 The Ultimate Prompt Refiner")
st.markdown("""
**Don't settle for average AI answers.** Tell me what you want to do, and I will 
ask you the right questions to build the *perfect* prompt for you.
""")

# 2. Sidebar for API Key
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Enter Gemini API Key", type="password")
    st.markdown("[Get a free API Key here](https://aistudio.google.com/app/apikey)")
    if st.button("Reset Conversation"):
        st.session_state.messages = []
        st.rerun()

# 3. Initialize Chat History & Model
if "messages" not in st.session_state:
    # This is the "System Prompt" from Part 1 defined in the code
    system_instruction = """
    You are an expert Prompt Engineer. When the user gives you a task, 
    DO NOT generate the prompt immediately. 
    Instead, ask 3-4 specific questions to clarify their goal (audience, tone, format). 
    Once they answer, generate the best possible prompt for them in a code block.
    """
    
    st.session_state.messages = [
        {"role": "model", "parts": ["Hi! I'm your Prompt Engineer. Tell me what you want the AI to do, and I'll help you perfect the request."]}
    ]
    st.session_state.chat_session = None

# 4. Main App Logic
if api_key:
    # Configure the model
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    
    # Start chat session if not started (maintaining history)
    if st.session_state.chat_session is None:
        history = [
            {"role": "user", "parts": ["Act as a system. " + st.session_state.messages[0]['parts'][0]]}, # Hack to set context
            {"role": "model", "parts": ["Understood. I am ready to refine prompts."]}
        ]
        st.session_state.chat_session = model.start_chat(history=[])

    # Display chat history
    for message in st.session_state.messages:
        # Skip system logic messages for cleaner UI
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["parts"][0])

    # User Input
    if prompt := st.chat_input("E.g., I want to write a marketing email..."):
        # Add user message to UI
        st.chat_message("user").markdown(prompt)
        st.session_state.messages.append({"role": "user", "parts": [prompt]})

        # Get response from Gemini
        try:
            # We append the system instruction context to the first message logic implicitly
            # or handle it via the chat session history.
            
            # Here we send the message to the model
            response = st.session_state.chat_session.send_message(prompt)
            
            # Display assistant response
            with st.chat_message("model"):
                st.markdown(response.text)
            
            st.session_state.messages.append({"role": "model", "parts": [response.text]})
            
        except Exception as e:
            st.error(f"Error: {e}")
else:
    st.warning("Please enter your API Key in the sidebar to start.")