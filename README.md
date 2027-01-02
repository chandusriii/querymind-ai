# QueryMind AI — Major Project
### Natural-Language Database Intelligence | LLM-Powered Text-to-SQL

QueryMind AI is an AI-powered application that lets users ask questions about structured business data in everyday English. Instead of manually writing SQL, a user can ask questions such as “Which customers have placed the highest-value orders?” and receive database results with a plain-language explanation.

The application uses Google Gemini to translate a natural-language question into SQL, applies validation and read-only execution safeguards, runs the approved query against a SQLite database, and presents the result through an interactive interface.

## What Problem Does It Address?

Working with relational databases often requires SQL knowledge. QueryMind AI explores a more accessible interface: users describe the information they need, while the application handles query generation, validation, execution, and explanation.

## How It Works

```text
User asks a question in plain English
              |
              v
Application prepares the database context
              |
              v
Google Gemini generates an SQL query
              |
              v
SQL validation and safety guardrails
              |
              v
Read-only SQLite query execution
              |
              v
Structured results are retrieved
              |
              v
Natural-language explanation is presented
```

1. **Question input:** The user enters a business question in natural language.
2. **Context and generation:** The application provides relevant database context to Gemini, which generates an SQL query.
3. **Validation:** The generated query is checked against SQL guardrails. Only permitted read-only SELECT queries proceed.
4. **Execution:** The query runs against SQLite using read-only access and execution/result limits.
5. **Explanation:** The application displays the retrieved data and explains the result in natural language.

## Key Features

- Natural-language-to-SQL generation using Google Gemini.
- SQL validation and read-only query execution.
- SQLite authorizer and query safeguards.
- Query result limits and execution time limits.
- Redis caching for successful query results.
- Langfuse tracing and observability.
- Interactive Streamlit and Gradio interfaces.
- A 10-question benchmark for checking SQL validity, execution, and result accuracy.

## Technology Stack

- **Language:** Python
- **LLM:** Google Gemini
- **LLM orchestration:** LangChain
- **Database:** SQLite
- **Interfaces:** Streamlit, Gradio
- **Caching:** Redis
- **Observability:** Langfuse
- **Data and validation:** Pandas, Pydantic
- **Testing:** Pytest

## Live Demo

**Try QueryMind AI:** https://querymind-ai-365g.onrender.com/

The public Gradio application is deployed on Render. It uses a sample business database containing customers, products, orders, order items, and payments.

> The Render free instance may spin down after inactivity, so the first request can take a little time to load. Its local filesystem is ephemeral; the sample database is initialized when the application starts.

## Evaluation

The repository includes a benchmark of 10 natural-language questions covering customers, products, orders, payments, and spending analysis.

The latest recorded benchmark run reported:

| Metric | Result |
|---|---:|
| SQL Validity Rate | 100% |
| Execution Accuracy Rate | 100% |
| Result Accuracy Rate | 100% |
| Overall Success Rate | 100% |

These figures apply only to the current 10-question benchmark and its comparison rules. They are not a guarantee of accuracy for arbitrary user questions.

Run the evaluation:

```bash
python -m evaluation.run_evaluation
```

The report is saved to `evaluation/reports/evaluation_report.json`.

## Database Schema

The sample SQLite database contains five related tables:

- `customers` — customer information.
- `products` — product details and stock information.
- `orders` — customer orders and order totals.
- `order_items` — products included in each order.
- `payments` — payment details and statuses.

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/chandusriii/querymind-ai.git
cd querymind-ai
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\\venv\\Scripts\\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_CACHE_TTL=3600

LANGFUSE_PUBLIC_KEY=your_langfuse_public_key
LANGFUSE_SECRET_KEY=your_langfuse_secret_key
LANGFUSE_HOST=https://cloud.langfuse.com
```

Keep real credentials in your local environment. Never commit API keys or secret values.

### 5. Initialize the database

```bash
python -m database.db
```

### 6. Start Redis

If Redis is not already running, start it with Docker:

```bash
docker run -d --name querymind-redis -p 6379:6379 redis:7-alpine
```

### 7. Launch the application

Streamlit:

```bash
streamlit run app.py
```

Gradio:

```bash
python gradio_app.py
```

## Security and Limitations

- Only permitted SELECT queries are allowed.
- Data-modification statements such as INSERT, UPDATE, and DELETE are rejected.
- SQLite is accessed in read-only mode.
- Query execution time and returned rows are limited.
- Query generation quality depends on the configured Gemini model and the clarity of the question.
- The benchmark covers a small set of predefined questions.
- Redis and Langfuse require their own service configuration.
- The hosted Render free service may spin down after inactivity and does not provide persistent local storage.

## Project Structure

```text
querymind-ai/
├── cache/
├── chains/
├── database/
├── evaluation/
├── prompts/
├── schemas/
├── tests/
├── utils/
├── app.py
├── gradio_app.py
├── config.py
├── main.py
├── requirements.txt
└── .env.example
```

## Author

**Chandu Sri** — AI/ML Engineer

- GitHub: https://github.com/chandusriii
- LinkedIn: https://linkedin.com/in/chandusri-ai-ml
- Portfolio: https://chandusriii.github.io/chandusriii/
