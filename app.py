import streamlit as st
from auth import get_current_user, login_view, logout_button

st.set_page_config(
    page_title="Catcher's Edge",
    layout="wide",
)

def main():
    user = get_current_user()

    st.sidebar.title("Catcher's Edge")
    if user:
        st.sidebar.write(f"Signed in as **{user['email']}**")
        logout_button()
        st.sidebar.markdown("---")
        st.sidebar.write("Use the pages in the sidebar navigation.")
        st.write("Use the sidebar to navigate: Team Dashboard, Roster, Add Game, Analytics, Videos, etc.")
    else:
        login_view()

if __name__ == "__main__":
    main()