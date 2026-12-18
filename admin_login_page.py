
import streamlit as st
from auth import login_admin
import time
import admin

st.set_page_config(
    page_title="Admin Portal",
    page_icon="🔐",
    layout="centered"
)

if "username" not in st.session_state:
    st.session_state.username = None

def login_page():
    st.markdown("""
    <style>
    .main {
        background-color: #f5f7fb;
    }

    .login-title {
        text-align: center;
        color: #17365D;
        font-size: 30px;
        font-weight: bold;
    }

    .stButton button {
        width: 100%;
        border-radius: 8px;
        height: 45px;
        background-color: #17365D;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<p class="login-title">ADMIN LOGIN</p>',unsafe_allow_html=True)

    st.write("Welcome! Please log in to continue.")

    username = st.text_input(
        "Username",
        key="login_username"
    )

    password = st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    if st.button("Login",type="primary"):
        if not username or not password:
            st.warning("Enter username and password.")

        else:
            try:
                if login_admin(username.strip(), password):
                    st.session_state.username = username.strip()
                    st.success("Login successful!")
                    time.sleep(2)
                    return True

                else:
                    st.error("Invalid username or password.")
                    time.sleep(2)
                    return False                    

            except Exception:
                st.error("Unable to connect to the database.")
                time.sleep(2)



