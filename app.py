import streamlit as st
import pandas as pd

from chains.query_pipeline import run_query


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="QueryMind AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main-title {
        font-size: 42px;
        font-weight: 750;
        color: #4F8BF9;
        margin-bottom: 0;
    }

    .subtitle {
        color: #9CA3AF;
        font-size: 16px;
        margin-top: 5px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 600;
        margin-top: 20px;
    }

    .success-box {
        padding: 15px;
        border-radius: 10px;
        background-color: rgba(34, 197, 94, 0.10);
        border: 1px solid rgba(34, 197, 94, 0.4);
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🧠 QueryMind AI")

    st.caption("Natural Language Database Intelligence")

    st.divider()

    st.markdown("### How it works")

    st.markdown("""
    1. Ask a database question.
    2. AI understands your intent.
    3. Gemini generates SQL.
    4. SQL is validated.
    5. SQLite retrieves results.
    6. AI explains the findings.
    """)

    st.divider()

    st.markdown("### Database Tables")

    st.markdown("""
    - Customers
    - Products
    - Orders
    - Order Items
    - Payments
    """)

    st.divider()

    st.caption("Powered by Google Gemini + LangChain + SQLite")


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<p class="main-title">QueryMind AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Transform natural language into intelligent database insights.</p>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# USER INPUT
# --------------------------------------------------

st.markdown("### Ask your database")

question = st.text_area(
    "Enter your question",
    placeholder="Example: Show me the top 5 customers by total spending",
    height=100,
    label_visibility="collapsed"
)

ask_button = st.button(
    "🚀 Ask QueryMind AI",
    type="primary",
    use_container_width=True
)


# --------------------------------------------------
# PIPELINE EXECUTION
# --------------------------------------------------

if ask_button:

    if not question.strip():

        st.warning("Please enter a database question.")

    else:

        with st.spinner("QueryMind AI is analyzing your question..."):

            response = run_query(question.strip())

        st.divider()

        if response.success:

            st.success("Query executed successfully!")

            # Natural-language explanation
            st.markdown("### 💡 AI Insights")

            st.markdown(response.explanation)

            # Generated SQL
            if response.sql_query:

                st.markdown("### Generated SQL")

                st.code(
                    response.sql_query,
                    language="sql"
                )

            # Database results
            if response.result is not None:

                st.markdown("### Database Results")

                if response.result:

                    dataframe = pd.DataFrame(response.result)

                    st.dataframe(
                        dataframe,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.caption(
                        f"Total records retrieved: {len(dataframe)}"
                    )

                else:

                    st.info("No records found.")

        else:

            st.warning(response.explanation)

            if response.error:

                st.error(response.error)

            if response.sql_query:

                with st.expander("Generated SQL"):

                    st.code(
                        response.sql_query,
                        language="sql"
                    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    "<center>QueryMind AI | Intelligent Natural Language to SQL Assistant</center>",
    unsafe_allow_html=True
)
