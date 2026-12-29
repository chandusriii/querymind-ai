from dotenv import load_dotenv
from langfuse import get_client

load_dotenv()

langfuse = get_client()

try:
    langfuse.auth_check()
    print("SUCCESS: Langfuse connection established!")

    with langfuse.start_as_current_observation(
        as_type="span",
        name="querymind-connection-test"
    ) as span:
        span.update(
            output="QueryMind AI connected successfully."
        )

    langfuse.flush()
    print("SUCCESS: Test trace sent to Langfuse!")

except Exception as error:
    print(f"Langfuse connection failed: {error}")