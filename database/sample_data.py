SAMPLE_DATA = {
    "customers": [
        ("Demo Customer", "demo.customer@example.com", "Vijayawada", "2025-01-15"),
        ("Rahul Kumar", "rahul@example.com", "Hyderabad", "2025-02-10"),
        ("Priya Sharma", "priya@example.com", "Bengaluru", "2025-03-05"),
        ("Arjun Reddy", "arjun@example.com", "Chennai", "2025-04-12"),
        ("Sneha Rao", "sneha@example.com", "Vijayawada", "2025-05-20"),
        ("Kiran Patel", "kiran@example.com", "Mumbai", "2025-06-18"),
        ("Ananya Das", "ananya@example.com", "Kolkata", "2025-07-22"),
        ("Vikram Singh", "vikram@example.com", "Delhi", "2025-08-14")
    ],

    "products": [
        ("Laptop", "Electronics", 65000, 15),
        ("Smartphone", "Electronics", 25000, 30),
        ("Headphones", "Electronics", 2500, 50),
        ("Office Chair", "Furniture", 8500, 12),
        ("Study Table", "Furniture", 12000, 8),
        ("Python Programming Book", "Books", 650, 100),
        ("Machine Learning Book", "Books", 950, 75),
        ("Smart Watch", "Electronics", 4500, 25),
        ("Wireless Mouse", "Accessories", 800, 60),
        ("Keyboard", "Accessories", 1500, 40)
    ],

    "orders": [
        (1, "2026-01-05", "Delivered", 67500),
        (2, "2026-01-10", "Delivered", 25000),
        (3, "2026-02-12", "Shipped", 5000),
        (4, "2026-02-18", "Processing", 8500),
        (5, "2026-03-01", "Delivered", 12000),
        (6, "2026-03-10", "Cancelled", 950),
        (7, "2026-04-05", "Delivered", 4500),
        (8, "2026-04-15", "Shipped", 2300),
        (1, "2026-05-02", "Delivered", 3150),
        (2, "2026-05-20", "Processing", 65000)
    ],

    "order_items": [
        (1, 1, 1, 65000),
        (1, 3, 1, 2500),
        (2, 2, 1, 25000),
        (3, 3, 2, 2500),
        (4, 4, 1, 8500),
        (5, 5, 1, 12000),
        (6, 7, 1, 950),
        (7, 8, 1, 4500),
        (8, 9, 1, 800),
        (8, 10, 1, 1500),
        (9, 6, 1, 650),
        (9, 7, 1, 950),
        (9, 3, 1, 2500),
        (10, 1, 1, 65000)
    ],

    "payments": [
        (1, "Credit Card", "Paid", 67500, "2026-01-05"),
        (2, "UPI", "Paid", 25000, "2026-01-10"),
        (3, "Debit Card", "Paid", 5000, "2026-02-12"),
        (4, "UPI", "Pending", 8500, "2026-02-18"),
        (5, "Credit Card", "Paid", 12000, "2026-03-01"),
        (6, "UPI", "Refunded", 950, "2026-03-10"),
        (7, "Debit Card", "Paid", 4500, "2026-04-05"),
        (8, "UPI", "Paid", 2300, "2026-04-15"),
        (9, "Credit Card", "Paid", 3150, "2026-05-02"),
        (10, "UPI", "Pending", 65000, "2026-05-20")
    ]
}
