
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="JOBify | Welcome",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

* {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0f172a, #172554, #312e81);
    color: white;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

/* Navbar */
.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 30px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px;
    backdrop-filter: blur(12px);
}

.logo {
    font-size: 27px;
    font-weight: 800;
    color: #60a5fa;
}

.nav-text {
    color: #cbd5e1;
    font-size: 14px;
}

/* Hero section */
.hero {
    text-align: center;
    padding: 100px 20px 50px 20px;
}

.hero h1 {
    font-size: 65px;
    font-weight: 800;
    color: white;
    margin-bottom: 10px;
}

.hero h1 span {
    color: #60a5fa;
}

.hero p {
    font-size: 21px;
    color: #cbd5e1;
    margin-bottom: 15px;
}

.highlight {
    color: #93c5fd;
    font-weight: 600;
}

/* Features */
.feature-card {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px;
    padding: 25px;
    text-align: center;
    min-height: 170px;
    transition: 0.3s;
}

.feature-card:hover {
    background: rgba(255,255,255,0.14);
    transform: translateY(-5px);
}

.feature-icon {
    font-size: 35px;
}

.feature-card h3 {
    color: #93c5fd;
    font-size: 19px;
}

.feature-card p {
    color: #cbd5e1;
    font-size: 13px;
}

/* Buttons */
.stButton > button {
    width: 100%;
    height: 52px;
    border-radius: 12px;
    border: none;
    font-weight: 600;
    font-size: 16px;
    background: linear-gradient(90deg, #3b82f6, #6366f1);
    color: white;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #2563eb, #4f46e5);
    transform: scale(1.02);
    color: white;
}

.footer {
    text-align: center;
    color: #94a3b8;
    font-size: 13px;
    margin-top: 70px;
}
</style>
""", unsafe_allow_html=True)


# Navbar
st.markdown("""
<div class="navbar">
    <div class="logo">💼 JOBify</div>
    <div class="nav-text">Your Career Journey Starts Here 🚀</div>
</div>
""", unsafe_allow_html=True)


# Hero section
st.markdown("""
<div class="hero">
    <h1>Welcome to <span>JOBify</span></h1>
    <p>Where you meet your <span class="highlight">first job.</span></p>
    <p style="font-size:16px;">
        Discover opportunities. Build your skills.
        Take the first step towards your dream career.
    </p>
</div>
""", unsafe_allow_html=True)


# Feature cards
st.markdown("### ✨ Why Choose JOBify?")
st.write("")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🔍</div>
        <h3>Find Opportunities</h3>
        <p>Explore job opportunities that match your skills and interests.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🚀</div>
        <h3>Start Your Career</h3>
        <p>Take your first step into the professional world with confidence.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🎯</div>
        <h3>Achieve Your Goals</h3>
        <p>Connect your ambitions with the right career opportunities.</p>
    </div>
    """, unsafe_allow_html=True)


# Authentication section
st.markdown("<br><br>", unsafe_allow_html=True)

st.markdown("""
<h2 style="text-align:center; color:white;">
    Ready to Begin?
</h2>
<p style="text-align:center; color:#cbd5e1;">
    Join JOBify and make your career dreams happen.
</p>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    pass

with col2:
    if st.button("✨ Sign Up – New User"):
        st.session_state.page = "open_signup"

    if st.button("🔐 Sign In – Existing User"):
        st.session_state.page = "open_signin"

with col3:
    pass


# Page navigation
if st.session_state.get("page") == "open_signup":
    st.switch_page("pages/signup.py")

elif st.session_state.get("page") == "open_signin":
    st.switch_page("pages/signin.py")


# Footer
st.markdown("""
<div class="footer">
    © 2026 JOBify | Empowering Your Career Journey 💙
</div>
""", unsafe_allow_html=True)
