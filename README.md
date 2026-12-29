# QueryMind AI

**QueryMind AI** is a natural-language-to-SQL application that allows users to query structured databases using everyday English. It uses Google Gemini to generate SQL queries, validates them with SQL guardrails, executes permitted queries against SQLite, and presents the results through interactive interfaces.

## Live Demo

**Try QueryMind AI:** https://querymind-ai-365g.onrender.com/

The public Gradio application is deployed on Render. The hosted demo uses a sample SQLite business database and supports natural-language questions about customers, products, orders, order items, and payments.

> The Render free instance may spin down after inactivity, so the first request can take a little time to load. Its filesystem is ephemeral; the demo initializes its sample database when the application starts.

## Features

- **Natural Language to SQL:** Converts user questions into SQL queries using Google Gemini.
- **SQL Validation:** Restricts execution to permitted read-only SELECT queries.
- **Database Security:** Uses read-only SQLite connections, an authorizer, execution time limits, and result limits.
- **Result Explanation:** Provides natural-language explanations of query results.
- **Redis Caching:** Caches successful query results to reduce repeated processing.
- **Langfuse Observability:** Tracks query execution and application traces.
- **Interactive Interfaces:** Supports both Streamlit and Gradio.
- **Evaluation:** Includes a benchmark of 10 questions to evaluate SQL validity, execution, and result accuracy.

## Architecture

```text
User Question
     |
     v
Natural Language Processing
     |
     v
Google Gemini
     |
     v
SQL Generation
     |
     v
SQL Validation and Guardrails
     |
     v
Redis Cache Check
     |
     v
Read-only SQLite Database
     |
     v
Query Results
     |
     v
Natural Language Explanation
     |
     v
Streamlit / Gradio Interface

Langfuse tracks application traces and query execution.
```

## Tech Stack

- Python
- Google Gemini
- LangChain
- SQLite
- Streamlit
- Gradio
- Redis
- Langfuse
- Pandas
- Pydantic
- Pytest

## Database Schema

The application uses five related tables:

- `customers` – Customer information.
- `products` – Product details and stock information.
- `orders` – Customer orders and order totals.
- `order_items` – Individual products within orders.
- `payments` – Payment details and statuses.

## Project Structure

```text
querymind-ai/
│
├── cache/
│   └── redis_cache.py
│
├── chains/
│   ├── query_pipeline.py
│   └── sql_validation.py
│
├── database/
│   ├── db.py
│   ├── schema.py
│   ├── sample_data.py
│   └── query_executor.py
│
├── evaluation/
│   ├── benchmark.py
│   ├── run_evaluation.py
│   └── reports/
│
├── prompts/
├── schemas/
├── tests/
├── utils/
│
├── app.py
├── gradio_app.py
├── config.py
├── main.py
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/chandusriii/querymind-ai.git
cd querymind-ai
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\\venv\\Scripts\\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize the database

```bash
python -m database.db
```

This creates the SQLite database and loads the sample data.

### 5. Configure environment variables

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

Keep your actual `.env` file private. Never commit API keys or secret credentials.

### 6. Start Redis

If Redis is not already running, you can start it using Docker:

```bash
docker run -d --name querymind-redis -p 6379:6379 redis:7-alpine
```

### 7. Run the application

**Streamlit:**

```bash
streamlit run app.py
```

**Gradio:**

```bash
python gradio_app.py
```

## Deployment

The Gradio interface is configured to bind to `0.0.0.0` and use the `PORT` environment variable when provided by the hosting platform.

The live demo is hosted on Render:

- **Service:** QueryMind AI
- **Public URL:** https://querymind-ai-365g.onrender.com/
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `python gradio_app.py`

Configure the required API credentials and observability settings as environment variables in the hosting dashboard. Do not commit secrets to the repository.

## Evaluation

QueryMind AI includes a benchmark containing 10 natural-language questions covering customer information, products, orders, payments, and spending analysis.

The evaluation script checks:

- SQL validity
- Query execution
- Result accuracy
- Overall benchmark success

Run the evaluation:

```bash
python -m evaluation.run_evaluation
```

The latest benchmark run achieved:

| Metric | Result |
|---|---:|
| SQL Validity Rate | 100% |
| Execution Accuracy Rate | 100% |
| Result Accuracy Rate | 100% |
| Overall Success Rate | 100% |

**Note:** These results reflect the current 10-question benchmark and its result-comparison rules. They should not be interpreted as universal accuracy across all possible user queries.

The evaluation report is saved in:

```text
evaluation/reports/evaluation_report.json
```

## Security and Guardrails

QueryMind AI includes multiple safeguards:

- Only SELECT queries are permitted.
- Data-modification statements such as INSERT, UPDATE, and DELETE are rejected.
- Unauthorized database tables are restricted.
- SQLite is opened in read-only mode.
- Query execution has a time limit.
- Query results have a maximum row limit.
- Redis caching is used for successful query results.

## Limitations

- Query generation depends on the capabilities of the configured Gemini model.
- The benchmark covers a limited set of predefined questions.
- Complex or ambiguous natural-language questions may require rephrasing.
- Redis and Langfuse integrations require their respective configurations.
- The Render free service may spin down after inactivity, and its local filesystem is not persistent.

## Author

**Chandu Sri**  
AI/ML Engineer

- GitHub: https://github.com/chandusriii
- LinkedIn: https://linkedin.com/in/chandusri-ai-ml
- Portfolio: https://chandusriii.github.io/chandusriii/
