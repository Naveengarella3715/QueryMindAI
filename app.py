
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from db_connection import get_connection
from query_executor import execute_question
from visualization_engine import create_visualization
from insights_engine import generate_insights
from sql_explainer import explain_sql
from report_generator import generate_pdf_report, generate_excel_report

from query_history import (
    create_history_table,
    save_query,
    get_query_history,
)

from voice_engine import listen_to_voice, speak_text


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DEEPu AI Assistant",
    page_icon="🤖",
    layout="wide",
)


# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================

DEFAULT_STATE = {
    "conversation_history": [],
    "last_generated_sql": None,
    "sql_explanation": None,
    "last_result_question": None,
    "last_result_sql": None,
    "last_result_df": None,
    "last_result_insights": None,
    "last_result_source": None,
}

for key, default_value in DEFAULT_STATE.items():

    if key not in st.session_state:
        st.session_state[key] = default_value


# ==========================================
# CONVERSATIONAL MEMORY
# ==========================================

def get_conversation_context():

    return st.session_state.conversation_history[-10:]


def remember_conversation(question, sql, result_df):

    result_preview = result_df.head(8).to_dict(
        orient="records"
    )

    assistant_context = (
        f"Previous user request: {question}\n"
        f"SQL generated for that request: {sql}\n"
        f"Result preview (up to 8 rows): "
        f"{json.dumps(result_preview, default=str)}\n"
        "Use this previous request and result to understand "
        "the next follow-up question. Generate a new SELECT "
        "query when needed."
    )

    history = st.session_state.conversation_history

    history.append({
        "role": "user",
        "content": str(question)
    })

    history.append({
        "role": "assistant",
        "content": assistant_context
    })

    st.session_state.conversation_history = history[-10:]


# ==========================================
# VOICE OUTPUT
# ==========================================

def speak_safely(message):

    try:

        if message:
            speak_text(str(message))

    except Exception as error:

        st.warning(
            f"Voice output unavailable: {error}"
        )


# ==========================================
# STORE QUERY RESULTS
# ==========================================

def store_query_results(
    question,
    sql,
    result_df,
    source
):

    st.session_state.last_result_question = question

    st.session_state.last_result_sql = sql

    st.session_state.last_result_df = result_df.copy()

    st.session_state.last_result_source = source

    st.session_state.last_result_insights = None

    st.session_state.last_generated_sql = sql

    st.session_state.sql_explanation = None

    # Generate insights once when a query succeeds.
    if not result_df.empty:

        try:

            with st.spinner("Analyzing your data..."):

                insights = generate_insights(
                    question,
                    result_df
                )

            st.session_state.last_result_insights = insights

        except Exception as error:

            st.session_state.last_result_insights = None

            st.warning(
                f"AI insights could not be generated: {error}"
            )


# ==========================================
# INITIALIZE QUERY HISTORY
# ==========================================

try:

    create_history_table()

except Exception as error:

    st.warning(
        f"Query history initialization failed: {error}"
    )


# ==========================================
# DATABASE FUNCTION
# ==========================================

def load_employee_data():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute("SELECT * FROM employees")

        records = cursor.fetchall()

        columns = [
            column[0]
            for column in cursor.description
        ]

        return pd.DataFrame(
            records,
            columns=columns
        )

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


# ==========================================
# REUSABLE QUERY RESULT DISPLAY
# ==========================================

def display_query_results(
    question,
    result_df,
    csv_filename,
    chart_key="result_chart_type"
):
    if result_df is None:
        return

    st.subheader("📋 Query Results")
    st.dataframe(result_df, width="stretch")

    # CSV DOWNLOAD
    if not result_df.empty:
        csv_data = result_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Results as CSV",
            data=csv_data,
            file_name=csv_filename,
            mime="text/csv",
            key=f"{chart_key}_csv_download",
        )

        # PDF AND EXCEL REPORT DOWNLOADS
        st.divider()
        st.subheader("📑 Download Business Reports")

        report_sql = st.session_state.get("last_result_sql") or ""
        report_insights = st.session_state.get("last_result_insights") or ""

        pdf_col, excel_col = st.columns(2)

        try:
            pdf_data = generate_pdf_report(
                question, report_sql, result_df, report_insights
            )
            pdf_col.download_button(
                label="📄 Download PDF Report",
                data=pdf_data,
                file_name="DEEPu_AI_Analytics_Report.pdf",
                mime="application/pdf",
                key=f"{chart_key}_pdf_download",
            )
        except Exception as error:
            pdf_col.error(f"PDF report generation failed: {error}")

        try:
            excel_data = generate_excel_report(
                question, report_sql, result_df, report_insights
            )
            excel_col.download_button(
                label="📊 Download Excel Report",
                data=excel_data,
                file_name="DEEPu_AI_Analytics_Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"{chart_key}_excel_download",
            )
        except Exception as error:
            excel_col.error(f"Excel report generation failed: {error}")

    # ANALYTICS SUMMARY
    st.subheader("📊 Analytics Summary")
    col1, col2 = st.columns(2)
    col1.metric("Records Returned", len(result_df))
    col2.metric("Columns Returned", len(result_df.columns))

    # ADVANCED VISUALIZATION
    st.divider()
    st.subheader("📊 Advanced Data Visualization")

    if not result_df.empty:
        chart_type = st.selectbox(
            "Choose visualization type:",
            ["auto", "bar", "line", "pie", "donut", "scatter", "histogram"],
            key=chart_key,
        )

        try:
            fig = create_visualization(result_df, chart_type=chart_type)
            if fig is not None:
                st.plotly_chart(fig, width="stretch")
            else:
                st.info(
                    "This chart type is not suitable "
                    "for the current query results."
                )
        except Exception as error:
            st.warning(f"Visualization error: {error}")
    else:
        st.info("No matching records available for visualization.")

    # AI INSIGHTS
    st.divider()
    st.subheader("🧠 AI Data Insights")
    insights = st.session_state.get("last_result_insights")

    if not result_df.empty and insights:
        st.markdown(str(insights))
    elif result_df.empty:
        st.info("No data available to generate insights.")
    else:
        st.info("AI insights are currently unavailable.")


# ==========================================
# DASHBOARD HEADING
# ==========================================

st.title("🤖 DEEPu AI")

st.subheader(
    "AI-Powered SQL Analytics Assistant"
)

st.caption(
    "Your intelligent analytics companion"
)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("DEEPu Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "SQL Assistant",
        "Query History",
        "Voice Assistant",
        "Security Center",
    ],
)

st.sidebar.divider()

st.sidebar.caption(
    f"Conversation memory: "
    f"{len(st.session_state.conversation_history) // 2} "
    f"recent turn(s)"
)

if st.sidebar.button("🧹 Clear Conversation Memory"):

    st.session_state.conversation_history = []

    st.rerun()


# ==========================================
# DASHBOARD MODULE
# ==========================================

if page == "Dashboard":

    st.subheader("Live Employee Database")

    try:

        employee_df = load_employee_data()

        st.dataframe(
            employee_df,
            width="stretch"
        )

        st.metric(
            "Total Employees",
            len(employee_df)
        )

    except Exception as error:

        st.error(
            f"Database Error: {error}"
        )

    st.divider()

    st.header("Business Analytics Overview")

    data = pd.DataFrame({
        "Month": [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
        ],
        "Revenue": [
            12000,
            15000,
            18000,
            14000,
            22000,
            26000,
        ],
        "Orders": [
            120,
            150,
            180,
            140,
            220,
            260,
        ],
    })

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Revenue",
        "₹1,07,000"
    )

    col2.metric(
        "Total Orders",
        "1,070"
    )

    col3.metric(
        "Average Revenue",
        "₹17,833"
    )

    st.divider()

    st.subheader("Monthly Revenue Analysis")

    fig = px.line(
        data,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue",
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.subheader("Sales Data")

    st.dataframe(
        data,
        width="stretch"
    )


# ==========================================
# SQL ASSISTANT MODULE
# ==========================================

elif page == "SQL Assistant":

    st.header("🤖 DEEPu AI - SQL Assistant")

    st.write(
        "Ask questions about your employee database "
        "using natural language. "
        "You can also ask follow-up questions."
    )

    question = st.text_input(
        "Ask DEEPu AI:",
        placeholder="Example: Who earns the second-highest salary?",
        key="text_sql_question",
    )

    # ASK DEEPU AI
    if st.button(
        "🚀 Ask DEEPu AI",
        type="primary"
    ):

        if question.strip():

            try:

                history_context = get_conversation_context()

                with st.spinner(
                    "DEEPu AI is thinking and querying MySQL..."
                ):

                    safe_sql, result_df = execute_question(
                        question.strip(),
                        conversation_history=history_context,
                    )

                save_query(
                    question.strip(),
                    safe_sql
                )

                remember_conversation(
                    question.strip(),
                    safe_sql,
                    result_df
                )

                store_query_results(
                    question.strip(),
                    safe_sql,
                    result_df,
                    "sql"
                )

                st.success(
                    "Query executed successfully!"
                )

            except Exception as error:

                st.error(
                    f"DEEPu AI Error: {error}"
                )

        else:

            st.warning(
                "Please enter a question."
            )

    # DISPLAY STORED SQL RESULTS
    if st.session_state.last_result_source == "sql":

        st.divider()

        st.subheader("Generated SQL")

        st.code(
            st.session_state.last_result_sql,
            language="sql"
        )

        display_query_results(
            st.session_state.last_result_question,
            st.session_state.last_result_df,
            "DEEPu_AI_Query_Results.csv",
            chart_key="sql_chart_type",
        )

        # SQL EXPLANATION
        st.divider()

        st.subheader(
            "🧠 Understand Your SQL Query"
        )

        if st.button(
            "📖 Explain SQL in Simple English"
        ):

            try:

                with st.spinner(
                    "DEEPu AI is explaining the SQL query..."
                ):

                    explanation = explain_sql(
                        st.session_state.last_result_sql
                    )

                st.session_state.sql_explanation = explanation

            except Exception as error:

                st.error(
                    f"SQL Explanation Error: {error}"
                )

        if st.session_state.sql_explanation:

            st.success(
                "SQL explanation generated successfully!"
            )

            st.markdown(
                st.session_state.sql_explanation
            )

    # CONVERSATION CONTEXT
    with st.expander(
        "View recent conversation context"
    ):

        if st.session_state.conversation_history:

            for message in st.session_state.conversation_history:

                role_label = (
                    "You"
                    if message["role"] == "user"
                    else "DEEPu AI context"
                )

                st.write(
                    f"**{role_label}:** {message['content']}"
                )

        else:

            st.info(
                "No conversation memory yet. "
                "Ask your first question."
            )


# ==========================================
# QUERY HISTORY MODULE
# ==========================================

elif page == "Query History":

    st.header(
        "📚 DEEPu AI - Query History"
    )

    try:

        history = get_query_history()

        if history:

            st.success(
                f"Total saved queries: {len(history)}"
            )

            for record in history:

                query_id, question, sql, executed_at = record

                with st.expander(
                    f"Query {query_id}: {question}"
                ):

                    st.write(
                        "**Executed At:**",
                        executed_at
                    )

                    st.subheader("Generated SQL")

                    st.code(
                        sql,
                        language="sql"
                    )

        else:

            st.info(
                "No query history available yet. "
                "Execute a question in SQL Assistant first."
            )

    except Exception as error:

        st.error(
            f"Query History Error: {error}"
        )


# ==========================================
# VOICE ASSISTANT MODULE
# ==========================================

elif page == "Voice Assistant":

    st.header(
        "🎤 DEEPu AI - Voice Assistant"
    )

    st.write(
        "Talk naturally with DEEPu AI and ask questions "
        "about your employee database. Follow-up questions "
        "share the same memory as the SQL Assistant."
    )

    st.info(
        "Click the microphone button and speak your question."
    )

    if st.button(
        "🎙️ Start Voice Assistant",
        type="primary"
    ):

        try:

            speak_safely(
                "Hi, I'm Deepu. How can I help you today?"
            )

            with st.spinner(
                "Listening to your question..."
            ):

                voice_question = listen_to_voice()

            if (
                not voice_question
                or not str(voice_question).strip()
            ):

                st.warning(
                    "I couldn't recognize your question. "
                    "Please try again."
                )

                speak_safely(
                    "Sorry, I couldn't understand you. Please try again."
                )

            else:

                voice_question = str(
                    voice_question
                ).strip()

                st.success(
                    "Voice recognized successfully!"
                )

                st.subheader("Your Question")

                st.write(voice_question)

                history_context = get_conversation_context()

                with st.spinner(
                    "DEEPu AI is generating SQL and querying MySQL..."
                ):

                    safe_sql, result_df = execute_question(
                        voice_question,
                        conversation_history=history_context,
                    )

                save_query(
                    voice_question,
                    safe_sql
                )

                remember_conversation(
                    voice_question,
                    safe_sql,
                    result_df
                )

                store_query_results(
                    voice_question,
                    safe_sql,
                    result_df,
                    "voice"
                )

                st.success(
                    "Query executed successfully!"
                )

                if st.session_state.last_result_insights:

                    spoken_response = " ".join(
                        str(
                            st.session_state.last_result_insights
                        ).split()
                    )[:500]

                    speak_safely(
                        f"Here is what I found. {spoken_response}"
                    )

                elif result_df.empty:

                    speak_safely(
                        "I couldn't find any matching records."
                    )

                else:

                    speak_safely(
                        f"I found {len(result_df)} records. "
                        "Please check your screen for the results."
                    )

        except Exception as error:

            st.error(
                f"Voice Assistant Error: {error}"
            )

            speak_safely(
                "Sorry, something went wrong while processing your request."
            )

    # DISPLAY STORED VOICE RESULTS
    if st.session_state.last_result_source == "voice":

        st.divider()

        st.subheader("Generated SQL")

        st.code(
            st.session_state.last_result_sql,
            language="sql"
        )

        display_query_results(
            st.session_state.last_result_question,
            st.session_state.last_result_df,
            "DEEPu_AI_Voice_Results.csv",
            chart_key="voice_chart_type",
        )

    # CONVERSATION CONTEXT
    with st.expander(
        "View recent conversation context"
    ):

        if st.session_state.conversation_history:

            for message in st.session_state.conversation_history:

                role_label = (
                    "You"
                    if message["role"] == "user"
                    else "DEEPu AI context"
                )

                st.write(
                    f"**{role_label}:** {message['content']}"
                )

        else:

            st.info(
                "No conversation memory yet. "
                "Ask your first question."
            )

