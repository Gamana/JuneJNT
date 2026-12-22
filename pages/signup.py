import os
import sys
from pathlib import Path

import django
import streamlit as st


DJANGO_PROJECT = Path(__file__).resolve().parents[1] / "jobify"
if str(DJANGO_PROJECT) not in sys.path:
    sys.path.insert(0, str(DJANGO_PROJECT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jobify.settings")
django.setup()

from delivery.models import Customer


st.set_page_config(
    page_title="JOBify | Sign Up",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    * { font-family: 'Poppins', sans-serif; }
    .stApp {
        background: linear-gradient(135deg, #0f172a, #172554, #312e81);
        color: white;
    }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { max-width: 900px; padding-top: 2rem; padding-bottom: 2rem; }
    .navbar {
        display: flex; justify-content: space-between; align-items: center;
        padding: 15px 30px; background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12); border-radius: 18px;
    }
    .logo { font-size: 27px; font-weight: 800; color: #60a5fa; }
    .nav-text { color: #cbd5e1; font-size: 14px; }
    .auth-hero { text-align: center; padding: 55px 20px 30px; }
    .auth-hero h1 { color: white; font-size: 42px; font-weight: 800; margin-bottom: 8px; }
    .auth-hero p { color: #cbd5e1; font-size: 16px; }
    div[data-testid="stForm"] {
        padding: 28px; background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12); border-radius: 18px;
    }
    div[data-testid="stTextInput"] label, div[data-testid="stTextArea"] label {
        color: #e2e8f0;
    }
    div[data-testid="stTextInput"] input, div[data-testid="stTextArea"] textarea {
        color: white; background: rgba(15,23,42,0.55);
        border: 1px solid rgba(255,255,255,0.2); border-radius: 10px;
    }
    .stButton > button, div[data-testid="stFormSubmitButton"] button {
        width: 100%; min-height: 50px; border: 0; border-radius: 12px;
        background: linear-gradient(90deg, #3b82f6, #6366f1);
        color: white; font-size: 16px; font-weight: 600;
    }
    .stButton > button:hover, div[data-testid="stFormSubmitButton"] button:hover {
        color: white; background: linear-gradient(90deg, #2563eb, #4f46e5);
    }
    .footer { text-align: center; color: #94a3b8; font-size: 13px; margin-top: 45px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="navbar">
        <div class="logo">💼 JOBify</div>
        <div class="nav-text">Your Career Journey Starts Here 🚀</div>
    </div>
    <div class="auth-hero">
        <h1>Create your account</h1>
        <p>Join JOBify and take the first step towards your career.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("signup_form"):
    username = st.text_input("Username", max_chars=20)
    password = st.text_input("Password", type="password", max_chars=20)
    email = st.text_input("Email", max_chars=20)
    mobile = st.text_input("Mobile", max_chars=10)
    address = st.text_area("Address", max_chars=50)
    submitted = st.form_submit_button("Create Account")

if submitted:
    username = username.strip()
    email = email.strip()
    mobile = mobile.strip()
    address = address.strip()

    if not all((username, password, email, mobile, address)):
        st.error("Please complete every field.")
    elif Customer.objects.filter(username=username).exists():
        st.error("That username is already in use. Please choose another.")
    else:
        Customer.objects.create(
            username=username,
            password=password,
            email=email,
            mobile=mobile,
            address=address,
        )
        st.success("Your account is ready. Sign in to continue.")
        st.page_link("pages/signin.py", label="Go to Sign In", icon="🔐")

st.markdown(
    '<div class="footer">© 2026 JOBify | Empowering Your Career Journey 💙</div>',
    unsafe_allow_html=True,
)