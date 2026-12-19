import streamlit as st

from utils.auth import (
    register_user,
    login_user
)


def auth_page():

    st.markdown("""
    <style>

    .main {
        background-color: #0E1117;
    }

    .auth-container {
        max-width: 450px;
        margin: 40px auto 20px auto;
        padding: 30px;
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 15px;
        text-align: center;
    }

    .auth-title {
        color: white;
        font-size: 30px;
        font-weight: bold;
    }

    .auth-subtitle {
        color: #9CA3AF;
        font-size: 14px;
    }

    .stButton button {
        width: 100%;
        border-radius: 8px;
        height: 45px;
        font-weight: bold;
    }

    </style>
    """, unsafe_allow_html=True)



    tab1, tab2 = st.tabs([
        "Login",
        "Create Account"
    ])


    # ==================================
    # LOGIN
    # ==================================

    with tab1:

        st.subheader("Welcome Back")

        with st.form("login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                if not email.strip() or not password:

                    st.error("Please enter email and password.")

                else:

                    success, user = login_user(
                        email,
                        password
                    )

                    if success:

                        st.session_state.authenticated = True

                        st.session_state.user = user

                        st.session_state.messages = []

                        st.session_state.current_session = None

                        st.session_state.pdf_processed = False

                        st.rerun()

                    else:

                        st.error(
                            "Invalid email or password."
                        )


    # ==================================
    # SIGNUP
    # ==================================

    with tab2:

        st.subheader("Create Your Account")

        with st.form("signup_form"):

            name = st.text_input(
                "Full Name",
                placeholder="Enter your name"
            )

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email",
                key="signup_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Minimum 8 characters",
                key="signup_password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if submitted:

                if not name.strip() or not email.strip():

                    st.error("Please fill in all fields.")

                elif password != confirm_password:

                    st.error("Passwords do not match.")

                else:

                    success, message = register_user(
                        name,
                        email,
                        password
                    )

                    if success:

                        st.success(message)

                        st.info(
                            "You can now login using your credentials."
                        )

                    else:

                        st.error(message)