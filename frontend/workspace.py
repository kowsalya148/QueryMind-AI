import math

import pandas as pd
import plotly.express as px
import streamlit as st

from api_client import api_request, APIError


def display_result(result):

    status = result["status"]

    if status == "succeeded":
        st.success("Query executed successfully.")

    elif status == "clarification":
        st.warning("Additional information required.")

    elif status == "blocked":
        st.error("Request blocked by security policy.")

    else:
        st.error("Query processing failed.")

    st.subheader("Answer")
    st.text(result["answer"])

    if status != "succeeded":
        return

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Rows returned",
        result["row_count"]
    )

    col2.metric(
        "Response time",
        f"{result['elapsed_ms'] / 1000:.2f} sec"
    )

    execution_ms = result.get("execution_ms")

    col3.metric(
        "SQL execution",
        f"{execution_ms} ms"
        if execution_ms is not None
        else "N/A"
    )

    if result.get("row_limit_reached"):
        st.warning("Maximum configured row limit reached.")

    if result.get("sql"):

        with st.expander("Generated SQL"):

            st.code(
                result["sql"],
                language="sql"
            )

    columns = result.get("columns", [])

    rows = result.get("rows", [])

    if not rows:

        st.info("No records found.")
        return

    # Ensure unique display column names
    display_columns = []

    for column in columns:

        name = column
        number = 2

        while name in display_columns:

            name = f"{column}_{number}"
            number += 1

        display_columns.append(name)

    dataframe = pd.DataFrame(
        rows,
        columns=display_columns
    )

    st.subheader("Query Results")

    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True
    )

    chart = result.get("chart")

    if (
        chart
        and chart["type"] == "bar"
        and chart["x"] in dataframe.columns
        and chart["y"] in dataframe.columns
        and len(set(columns)) == len(columns)
    ):

        chart_data = dataframe.copy()

        chart_data[chart["y"]] = pd.to_numeric(
            chart_data[chart["y"]],
            errors="coerce"
        )

        if chart_data[chart["y"]].map(
            math.isfinite
        ).all():

            st.subheader("Data Visualization")

            figure = px.bar(
                chart_data,
                x=chart["x"],
                y=chart["y"],
                title=chart["title"],
                color_discrete_sequence=["#087E83"]
            )

            figure.update_layout(
                template="plotly_white",
                xaxis_title=chart["x"].replace("_", " ").title(),
                yaxis_title=chart["y"].replace("_", " ").title()
            )

            st.plotly_chart(
                figure,
                use_container_width=True
            )
def question_interface(token, session_id):

    st.subheader("Ask your data")

    with st.form(
        "question_form",
        clear_on_submit=True
    ):

        question = st.text_area(
            "Enter your question",
            placeholder=(
                "How many employees are in each department?"
            ),
            max_chars=4000,
            height=100
        )

        submitted = st.form_submit_button(
            "Run analysis",
            type="primary"
        )

    if submitted:

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            st.session_state.pop(
                "latest_query_result",
                None
            )

            try:

                with st.spinner(
                    "Analyzing your question..."
                ):

                    result = api_request(
                        "POST",
                        "/queries",
                        token=token,
                        data={
                            "session_id": session_id,
                            "question": question.strip()
                        }
                    )

                st.session_state["latest_query_result"] = {
                    "session_id": session_id,
                    "question": question.strip(),
                    "result": result
                }

            except APIError as error:

                st.error(str(error))

    latest = st.session_state.get(
        "latest_query_result"
    )

    if latest and latest["session_id"] == session_id:

        st.divider()

        st.caption("Your question")

        st.text(latest["question"])

        display_result(latest["result"])
def history_interface(token, session_id):

    st.subheader("Query History")

    page = st.number_input(
        "Page",
        min_value=1,
        value=1,
        step=1,
        key=f"history_page_{session_id}"
    )

    try:

        response = api_request(
            "GET",
            f"/sessions/{session_id}/queries",
            token=token,
            params={
                "page": int(page),
                "page_size": 10
            }
        )

        history = response["results"]

        st.caption(
            f"Total queries: {response['count']}"
        )

        if not history:

            st.info("No query history on this page.")
            return

        for item in history:

            question = item["question"]

            status = item["status"].upper()

            with st.expander(
                f"{status} — {question[:80]}"
            ):

                st.caption(
                    f"Created: {item['created_at']}"
                )

                st.markdown("**Question**")
                st.text(question)

                st.markdown("**Answer**")
                st.text(
                    item.get("answer")
                    or "Processing..."
                )

                if item.get("approved_sql"):

                    st.code(
                        item["approved_sql"],
                        language="sql"
                    )

                st.write(
                    "Rows returned:",
                    item.get("row_count")
                )

    except APIError as error:

        st.error(str(error))
def render_workspace(token, session_id):

    analysis_tab, history_tab = st.tabs(
        [
            "AI Analysis",
            "Query History"
        ]
    )

    with analysis_tab:

        question_interface(
            token,
            session_id
        )

    with history_tab:

        history_interface(
            token,
            session_id
        )