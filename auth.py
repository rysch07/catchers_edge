import streamlit as st
from supabase_client import get_supabase_client

SESSION_KEY = "ce_user"

def get_current_user():
    return st.session_state.get(SESSION_KEY)

def require_auth():
    user = get_current_user()
    if not user:
        st.warning("Please log in to access Catcher's Edge.")
        st.stop()
    return user

def login_view():
    st.title("Catcher's Edge – Login")

    tab_login, tab_signup = st.tabs(["Login", "Sign up"])

    supabase = get_supabase_client()

    with tab_login:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Log in"):
            if not email or not password:
                st.error("Email and password required.")
            else:
                res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                if res.user:
                    st.session_state[SESSION_KEY] = {
                        "id": res.user.id,
                        "email": res.user.email,
                    }
                    st.success("Logged in. Reload the page or go to a section.")
                else:
                    st.error("Invalid credentials.")

    with tab_signup:
        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_password")
        if st.button("Create account"):
            if not email or not password:
                st.error("Email and password required.")
            else:
                res = supabase.auth.sign_up({"email": email, "password": password})
                if res.user:
                    st.success("Account created. Check your email if confirmation is required, then log in.")
                else:
                    st.error("Could not create account.")

def logout_button():
    if st.sidebar.button("Log out"):
        if SESSION_KEY in st.session_state:
            del st.session_state[SESSION_KEY]
        st.experimental_rerun()