# QueryMind AI

**QueryMind AI** is a natural-language-to-SQL application that lets users ask questions about a sample business database in plain English. It uses Google Gemini to interpret questions, generate SQLite queries, and explain the returned data through a Streamlit interface.

> The project is an educational AI engineering application. SQL validation and SQLite read-only execution provide defensive controls, but this should not be treated as a fully production-hardened SQL execution service.

## Features

- **Natural-language query understanding** — identifies the user's intent and whether clarification is needed.
- **AI-powered SQL generation** — converts supported questions into SQLite `SELECT` queries.
- **SQL validation** — checks generated SQL before execution.
- **Read-only database access** — opens the SQLite database in read-only mode.
- **SQLite authorization** — restricts accessible tables and allowed SQL functions.
- **Execution limits** — applies a query time limit and caps returned rows.
- **AI result explanations** — summarizes query results in natural language.
- **Clarification handling** — asks for more detail when a question is ambiguous.
- **Streamlit interface** — provides a simple UI for submitting questions and inspecting SQL and results.
- **LangChain Runnable pipeline** — orchestrates understanding, generation, execution, and explanation.

## Architecture

```text
User question
     |
     v
Streamlit interface (app.py)
     |
     v
Query pipeline (LangChain Runnables)
     |
     +--> Query understanding
     |        |
     |        +--> Clarification response (when needed)
     |
     +--> SQL generation (Gemini)
              |
              v
        SQL validation
              |
              v
        SQLite query executor
        - read-only connection
        - SQLite authorizer
        - execution time limit
        - maximum result rows
              |
              v
        Result explanation (Gemini)
              |
              v
        Structured response to Streamlit
```

## Technology Stack

- Python
- Streamlit
- LangChain / LangChain Core
- Google Gemini through `langchain-google-genai`
- SQLite
- Pandas
- Pydantic
- python-dotenv
- Pytest (for automated tests, if the test suite is included in the repository)

## Database Schema

The sample SQLite database (`querymind.db`) contains these tables:

| Table | Example columns |
|---|---|
| `customers` | `customer_id`, `name`, `email`, `city`, `signup_date` |
| `products` | `product_id`, `product_name`, `category`, `price`, `stock` |
| `orders` | `order_id`, `customer_id`, `order_date`, `status`, `total_amount` |
| `order_items` | `item_id`, `order_id`, `product_id`, `quantity`, `unit_price` |
| `payments` | `payment_id`, `order_id`, `payment_method`, `payment_status`, `amount`, `payment_date` |

The relationships include customers-to-orders, orders-to-order-items, products-to-order-items, and orders-to-payments.

## Project Structure

```text
querymind-ai/
├── chains/
│   ├── __init__.py
│   ├── query_understanding.py
│   ├── sql_generation.py
│   ├── sql_validation.py
│   ├── result_explanation.py
│   └── query_pipeline.py
├── database/
│   └── query_executor.py
├── schemas/
│   └── output_models.py
├── utils/
├── app.py
├── main.py
├── config.py
├── querymind.db
├── .env.example
├── .gitignore
└── requirements.txt
```

The exact files may vary as the project evolves. Keep `querymind.db` in the project root unless you also update the database path configured in `database/query_executor.py`.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/chandusriii/querymind-ai.git
cd querymind-ai
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

If `requirements.txt` is populated:

```bash
pip install -r requirements.txt
```

If you are setting up the environment before the dependency file is finalized, install the core packages:

```bash
pip install streamlit pandas python-dotenv pydantic langchain langchain-core langchain-google-genai pytest
```

### 4. Configure environment variables

Create a local `.env` file in the project root. You can start from `.env.example`:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

Add your own Google AI API key and model name to `.env`:

```env
GOOGLE_API_KEY=your_google_ai_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Use a model that is available to your Google AI account and supported by the installed integration.

**Important:** Never commit `.env`, API keys, or other credentials. Keep `.env` listed in `.gitignore`. Commit only `.env.example` with placeholder values.

### 5. Run the application

From the project root, with the virtual environment activated:

```bash
streamlit run app.py
```

Streamlit will print a local address in the terminal. Open that address in your browser.

## Example Questions

Try questions such as:

```text
Show me all customers.
Show all customers from Vijayawada.
Show the total number of orders for each order status.
Show product names and their total quantities sold.
Show me the top 5 customers by total spending.
Show me customers from Antarctica.
```

For an ambiguous question such as `Show me the data`, the application should ask which information or table the user wants to explore.

## Running Tests

If the project's automated tests are stored in a `tests/` directory, run:

```bash
pytest -v
```

To check Python syntax for the main pipeline and query executor:

```bash
python -m py_compile chains/query_pipeline.py
python -m py_compile database/query_executor.py
```

Run tests from the project root with the virtual environment activated.

## Security and Limitations

QueryMind AI includes several defensive measures:

- Generated SQL is checked before execution.
- The SQLite connection is opened in read-only mode.
- A SQLite authorizer limits table reads and SQL functions.
- Query execution has a progress-handler time limit.
- Results are capped to a configured maximum row count.
- API credentials are loaded from environment variables rather than hard-coded in source files.

These controls reduce risk but do not guarantee that arbitrary model-generated SQL is safe. Regex-based SQL validation has limitations, and a SQLite progress handler is not a strict wall-clock process timeout. Before using this design with sensitive or production data, add parser-based SQL validation, stricter schema/column allowlists, robust isolation, access controls, monitoring, and security testing.

Do not place real customer information, passwords, API keys, or other secrets in the sample database or repository.

## Current Scope

This project currently demonstrates a single-user local workflow with a SQLite sample database and a Streamlit frontend. Authentication, multi-user access control, production deployment, and enterprise-grade database governance are outside the current scope unless implemented separately.

## Future Enhancements

- Support additional database engines.
- Add query history and saved questions.
- Add visual charts for analytical results.
- Improve schema-aware SQL generation.
- Add stronger parser-based SQL validation.
- Add authentication and role-based access control.
- Add deployment and observability workflows.

## Author

**Chandu Sri**  
AI/ML Engineer

- GitHub: [@chandusriii](https://github.com/chandusriii)
- Project repository: [QueryMind AI](https://github.com/chandusriii/querymind-ai)
