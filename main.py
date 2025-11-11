import streamlit as st
import numpy as np
import tempfile
import os
from llm import chat_with_agent
import json
import pandas as pd
import re
from utils.pattern_extraction import extract_charts_from_text
import matplotlib.pyplot as plt

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="AI File Chat",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- DARK MODE STYLING ---
st.markdown("""
    <style>
    body {
        background-color: #0f172a;
    }
    .stApp {
        background-color: #0f172a;
        color: #e5e7eb;
        font-family: 'Inter', sans-serif;
    }
    .main-title {
        font-size: 2rem;
        text-align: center;
        font-weight: 700;
        margin-bottom: 0.5em;
        color: #60a5fa;
    }
    .subtext {
        text-align: center;
        color: #94a3b8;
        margin-bottom: 2em;
    }
    .stTextInput > div > div > input {
        border-radius: 10px;
        background-color: #1e293b;
        color: #f1f5f9;
    }
    .stSelectbox > div {
        border-radius: 10px;
        background-color: #1e293b;
        color: #f1f5f9;
    }
    .stFileUploader > div {
        border-radius: 10px;
        background-color: #1e293b;
        color: #f1f5f9;
    }
    .stButton > button {
        background-color: #2563eb;
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: 600;
        transition: all 0.3s ease-in-out;
    }
    .stButton > button:hover {
        background-color: #1e40af;
        transform: scale(1.03);
    }
    .chat-container {
        background-color: #1e293b;
        padding: 1.5em;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.5);
        margin-bottom: 1em;
    }
    .footer-note {
        text-align: center;
        font-size: 0.8rem;
        color: #64748b;
        margin-top: 3em;
    }
    </style>
""", unsafe_allow_html=True)

# --- SESSION MANAGEMENT ---
if "page" not in st.session_state:
    st.session_state.page = "setup"

# --- PAGE 1: SETUP ---
if st.session_state.page == "setup":
    st.markdown("<div class='main-title'>🔐 Connect to AI Platform</div>", unsafe_allow_html=True)
    st.markdown("<p class='subtext'>Provide your API key, choose a platform, and upload your data file to begin.</p>", unsafe_allow_html=True)

    with st.container():
        api_key = st.text_input("🔑 Enter your API Key", type="password", placeholder="sk-...")
        platform = st.selectbox("🌍 Select AI Platform", ["Google", "Anthropic", "OpenAI"])
        uploaded_file = st.file_uploader("📁 Upload your file", type=["csv", "xlsx", "xls"])

        if api_key and platform and uploaded_file:
            # Save uploaded file to a temporary location
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                tmp_file.write(uploaded_file.read())
                temp_file_path = tmp_file.name

            # --- Save everything in session state for reuse ---
            st.session_state.api_key = api_key
            st.session_state.platform = platform
            st.session_state.uploaded_file = uploaded_file
            st.session_state.temp_file_path = temp_file_path

            st.success("✅ All set! Your data is saved in session memory.")
            st.info(f"📂 Temporary file stored at: `{temp_file_path}`")

            if st.button("🚀 Start Chatting", use_container_width=True):
                st.session_state.page = "chat"
                st.rerun()

    st.markdown("<p class='footer-note'>Built with ❤️ using Streamlit</p>", unsafe_allow_html=True)

# --- PAGE 2: CHAT INTERFACE ---
elif st.session_state.page == "chat":
    # Sidebar info summary
    with st.sidebar:
        st.title("⚙️ Session Info")
        st.success("Connected Successfully")
        st.write(f"**Platform:** {st.session_state.platform}")
        st.write(f"**File:** {st.session_state.uploaded_file.name}")
        st.write(f"**Temp File:** `{st.session_state.temp_file_path}`")
        st.write(f"**API Key:** 🔒 Stored in session")

        if st.button("🔙 Go Back"):
            st.session_state.page = "setup"
            st.rerun()

    st.markdown(
        f"<div class='main-title'>💬 Chat with your {st.session_state.platform} Assistant</div>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p class='subtext'>Ask questions or interact with your uploaded file.</p>",
        unsafe_allow_html=True
    )

    # --- Initialize chat history ---
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Hello! How can I assist you with your file today?"
        })
    
    # --- Display chat messages from history ---
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # --- React to user input ---
    if prompt := st.chat_input("What is up?"):
        # User message
        st.chat_message("user").markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        response = chat_with_agent(
            prompt,
            file_path=st.session_state.temp_file_path,
            platform=st.session_state.platform,
            api_key=st.session_state.api_key
        )

        # --- Assistant rendering ---
        with st.chat_message("assistant"):
            charts, cleaned_text = extract_charts_from_text(response)

            # Display explanation text first
            if cleaned_text:
                st.markdown(cleaned_text)

            # Plot each chart found
            for chart_type, data in charts:
                try:
                    df = pd.DataFrame(data)
                    print(df)
                except Exception:
                    st.warning("⚠️ Could not parse chart data.")
                    continue

                if "label" not in df.columns:
                    st.warning("⚠️ No 'label' column found in chart data.")
                    st.dataframe(df)
                    continue

                # --- Dynamically detect numeric columns ---
                numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

                if not numeric_cols:
                    st.warning("⚠️ No numeric columns found to visualize.")
                    st.dataframe(df)
                    continue

                st.markdown(f"**{chart_type.title()}**")

                # --- Bar Chart ---
                if chart_type.lower().startswith("bar"):
                    st.bar_chart(df.set_index("label")[numeric_cols])

                # --- Line Chart ---
                elif chart_type.lower().startswith("line"):
                    st.line_chart(df.set_index("label")[numeric_cols])

                # --- Pie Chart ---
                elif chart_type.lower().startswith("pie"):
                    # Pick the first numeric column for pie chart
                    col_to_plot = numeric_cols[0]
                    fig, ax = plt.subplots()
                    ax.pie(df[col_to_plot], labels=df["label"], autopct="%1.1f%%")
                    st.pyplot(fig)

                elif chart_type.lower().startswith("scatter"):
                    if {"x", "y"}.issubset(df.columns):
                        st.scatter_chart(df[["x", "y"]])
                    else:
                        # Fallback to first numeric column
                        st.scatter_chart(df.set_index("label")[numeric_cols[0]])

                else:
                    st.dataframe(df)

            # Add assistant message to session
            st.session_state.messages.append({"role": "assistant", "content": response})


    st.markdown("<p class='footer-note'>Dark Mode • Streamlit UI</p>", unsafe_allow_html=True)
