"""Gradio interface for QueryMind AI.

Run with:
    python gradio_app.py
"""

import gradio as gr

from chains.query_pipeline import run_query


def answer_question(question: str):
    """Run the QueryMind pipeline and format its response for Gradio."""
    if not isinstance(question, str) or not question.strip():
        return (
            "Please enter a database question.",
            "",
            [],
            "No query submitted.",
        )

    response = run_query(question.strip())

    if response.success:
        rows = response.result or []
        status = f"Success — {len(rows)} record(s) returned."
        return (
            response.explanation,
            response.sql_query or "",
            rows,
            status,
        )

    return (
        response.explanation,
        response.sql_query or "",
        [],
        response.error or "The query could not be completed.",
    )


with gr.Blocks(title="QueryMind AI", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
        # 🧠 QueryMind AI
        ### Natural-language database intelligence

        Ask questions about the sample business database in plain English.
        QueryMind understands your question, generates read-only SQL,
        validates it, retrieves the data, and explains the results.
        """
    )

    with gr.Row():
        with gr.Column(scale=3):
            question = gr.Textbox(
                label="Your database question",
                placeholder="Example: Show the top 5 customers by total spending",
                lines=3,
            )
            with gr.Row():
                submit = gr.Button("Ask QueryMind AI", variant="primary")
                clear = gr.ClearButton(
                    components=[question],
                    value="Clear",
                )

        with gr.Column(scale=1):
            gr.Markdown(
                """
                **Available tables**
                - Customers
                - Products
                - Orders
                - Order items
                - Payments
                """
            )

    status = gr.Markdown()

    explanation = gr.Markdown()

    sql_output = gr.Code(
        label="Generated SQL",
        language="sql",
        interactive=False,
    )

    results = gr.JSON(label="Database results")

    submit.click(
        fn=answer_question,
        inputs=question,
        outputs=[explanation, sql_output, results, status],
    )

    question.submit(
        fn=answer_question,
        inputs=question,
        outputs=[explanation, sql_output, results, status],
    )

    clear.click(
        fn=lambda: ("", "", [], ""),
        inputs=None,
        outputs=[explanation, sql_output, results, status],
    )


if __name__ == "__main__":
    import os
    from database.db import initialize_database

    initialize_database()

    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
    )
