import streamlit as st
from workspace import render_workspace
from api_client import api_request, APIError


st.set_page_config(
    page_title="QueryMind AI",
    page_icon="📊",
    layout="wide"
)


def logout():

    for key in list(st.session_state.keys()):
        del st.session_state[key]

    st.rerun()


def login_page():

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.title("QueryMind AI")

        st.caption(
            "Intelligent Natural Language Data Analytics"
        )

        st.subheader("Sign in")

        with st.form("login_form", clear_on_submit=True):

            email = st.text_input(
                "Email",
                placeholder="analyst@example.com"
            )

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Sign in",
                type="primary",
                use_container_width=True
            )

        if submitted:

            try:

                result = api_request(
                    "POST",
                    "/auth/login",
                    data={
                        "email": email,
                        "password": password
                    }
                )

                st.session_state["access_token"] = (
                    result["access_token"]
                )

                st.rerun()

            except APIError as error:

                st.error(str(error))


def dashboard():

    token = st.session_state["access_token"]

    with st.sidebar:

        st.title("QueryMind AI")

        if st.button("Sign out", use_container_width=True):
            logout()

        st.divider()

        try:

            profile = api_request(
                "GET",
                "/auth/me",
                token=token
            )

            st.write(profile["email"])
            st.caption(f"Role: {profile['role']}")

        except APIError as error:

            st.error(str(error))
            st.stop()

        st.divider()

        st.subheader("Sessions")

        with st.form(
            "new_session_form",
            clear_on_submit=True
        ):

            title = st.text_input(
                "Session name",
                max_chars=150
            )

            create = st.form_submit_button(
                "Create session"
            )

        if create:

            try:

                result = api_request(
                    "POST",
                    "/sessions",
                    token=token,
                    data={
                        "title": title.strip() or "New Session"
                    }
                )

                st.session_state["selected_session"] = (
                    result["id"]
                )

                st.rerun()

            except APIError as error:

                st.error(str(error))

        try:

            response = api_request(
                "GET",
                "/sessions",
                token=token,
                params={
                    "page": 1,
                    "page_size": 100
                }
            )

            sessions = response["results"]

        except APIError as error:

            st.error(str(error))
            st.stop()

        session_labels = {
            session["id"]: session["title"]
            for session in sessions
        }

        if sessions:

            if (
                st.session_state.get("selected_session")
                not in session_labels
            ):

                st.session_state["selected_session"] = (
                    sessions[0]["id"]
                )

            selected_session = st.selectbox(
                "Select session",
                options=list(session_labels.keys()),
                format_func=lambda value: session_labels[value],
                key="selected_session"
            )

        else:

            selected_session = None
            st.info("Create your first session.")

    st.title("Analytics Workspace")

    if not selected_session:

        st.info("Create or select a session to begin.")
        return

    st.subheader(session_labels[selected_session])

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Available sessions",
            response["count"]
        )

    with col2:

        st.metric(
            "Access role",
            profile["role"]
        )

    render_workspace(
    token,
    selected_session
)


if "access_token" not in st.session_state:

    login_page()

else:

    dashboard()