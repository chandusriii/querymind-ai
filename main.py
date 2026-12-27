from database.query_executor import execute_query


test_queries = [
    {
        "name": "Show all customers",
        "query": "SELECT * FROM customers;"
    },
    {
        "name": "Top 5 customers by spending",
        "query": """
            SELECT
                c.customer_id,
                c.name,
                SUM(o.total_amount) AS total_spending
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            GROUP BY c.customer_id, c.name
            ORDER BY total_spending DESC
            LIMIT 5;
        """
    },
    {
        "name": "Unauthorized query",
        "query": "SELECT * FROM employees;"
    }
]


if __name__ == "__main__":

    print("\nQUERYMIND AI - DATABASE EXECUTION TEST")
    print("=" * 50)

    for test in test_queries:

        print(f"\nTEST: {test['name']}")

        result = execute_query(test["query"])

        if result["success"]:
            print("Status: SUCCESS")
            print("Rows:", result["row_count"])
            print("Results:", result["data"])
        else:
            print("Status: BLOCKED / FAILED")
            print("Error:", result["error"])