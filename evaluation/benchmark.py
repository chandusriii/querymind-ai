BENCHMARK_DATASET = [

    {
        "id": 1,
        "question": "How many customers are registered?",
        "reference_sql": """
            SELECT COUNT(*) AS total_customers
            FROM customers
        """
    },

    {
        "id": 2,
        "question": "Show the names and cities of all customers.",
        "reference_sql": """
            SELECT name, city
            FROM customers
        """
    },

    {
        "id": 3,
        "question": "Show all products that are currently in stock.",
        "reference_sql": """
            SELECT product_name, category, price, stock
            FROM products
            WHERE stock > 0
        """
    },

    {
        "id": 4,
        "question": "How many products are available in each category?",
        "reference_sql": """
            SELECT category, COUNT(*) AS product_count
            FROM products
            GROUP BY category
        """
    },

    {
        "id": 5,
        "question": "How many orders are present in the database?",
        "reference_sql": """
            SELECT COUNT(*) AS total_orders
            FROM orders
        """
    },

    {
        "id": 6,
        "question": (
            "What is the sum of total_amount across all orders, "
            "regardless of order status?"
        ),
        "reference_sql": """
            SELECT SUM(total_amount) AS total_revenue
            FROM orders
        """
    },

    {
        "id": 7,
        "question": "Show the number of orders placed by each customer.",
        "reference_sql": """
            SELECT
                customers.name,
                COUNT(orders.order_id) AS order_count
            FROM customers
            LEFT JOIN orders
                ON customers.customer_id = orders.customer_id
            GROUP BY
                customers.customer_id,
                customers.name
        """
    },

    {
        "id": 8,
        "question": "Show the total amount spent by each customer.",
        "reference_sql": """
            SELECT
                customers.name,
                COALESCE(SUM(orders.total_amount), 0) AS total_spending
            FROM customers
            LEFT JOIN orders
                ON customers.customer_id = orders.customer_id
            GROUP BY
                customers.customer_id,
                customers.name
        """
    },

    {
        "id": 9,
        "question": "Show the total payment amount for each payment status.",
        "reference_sql": """
            SELECT
                payment_status,
                SUM(amount) AS total_amount
            FROM payments
            GROUP BY payment_status
        """
    },

    {
        "id": 10,
        "question": "Which are the five customers with the highest total spending?",
        "reference_sql": """
            SELECT
                customers.name,
                SUM(orders.total_amount) AS total_spending
            FROM customers
            JOIN orders
                ON customers.customer_id = orders.customer_id
            GROUP BY
                customers.customer_id,
                customers.name
            ORDER BY total_spending DESC
            LIMIT 5
        """
    }

]