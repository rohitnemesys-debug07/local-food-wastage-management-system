ANALYSIS_QUERIES = [
    {
        "title": "1. Providers and receivers by city",
        "question": "How many food providers and receivers are there in each city?",
        "sql": """
        SELECT city,
               SUM(provider_count) AS providers,
               SUM(receiver_count) AS receivers
        FROM (
            SELECT City AS city, COUNT(*) AS provider_count, 0 AS receiver_count FROM providers GROUP BY City
            UNION ALL
            SELECT City AS city, 0 AS provider_count, COUNT(*) AS receiver_count FROM receivers GROUP BY City
        ) city_counts
        GROUP BY city
        ORDER BY city;
        """,
    },
    {
        "title": "2. Provider type contributing the most food",
        "question": "Which type of food provider contributes the most food?",
        "sql": """
        SELECT Provider_Type, SUM(Quantity) AS total_quantity
        FROM food_listings
        GROUP BY Provider_Type
        ORDER BY total_quantity DESC;
        """,
    },
    {
        "title": "3. Provider contact directory by city",
        "question": "What is the contact information of food providers in each city?",
        "sql": """
        SELECT City, Name, Type, Address, Contact
        FROM providers
        ORDER BY City, Name;
        """,
    },
    {
        "title": "4. Receivers with the most claims",
        "question": "Which receivers have claimed the most food?",
        "sql": """
        SELECT r.Receiver_ID, r.Name, r.Type, r.City, COUNT(c.Claim_ID) AS claim_count
        FROM receivers r
        LEFT JOIN claims c ON c.Receiver_ID = r.Receiver_ID
        GROUP BY r.Receiver_ID, r.Name, r.Type, r.City
        ORDER BY claim_count DESC, r.Name;
        """,
    },
    {
        "title": "5. Total quantity of food available",
        "question": "What is the total quantity of food available from all providers?",
        "sql": """
        SELECT SUM(Quantity) AS total_available_quantity
        FROM food_listings;
        """,
    },
    {
        "title": "6. City with the highest number of listings",
        "question": "Which city has the highest number of food listings?",
        "sql": """
        SELECT Location AS city, COUNT(*) AS listing_count
        FROM food_listings
        GROUP BY Location
        ORDER BY listing_count DESC, city;
        """,
    },
    {
        "title": "7. Most commonly available food types",
        "question": "What are the most commonly available food types?",
        "sql": """
        SELECT Food_Type, COUNT(*) AS listing_count, SUM(Quantity) AS total_quantity
        FROM food_listings
        GROUP BY Food_Type
        ORDER BY listing_count DESC, total_quantity DESC;
        """,
    },
    {
        "title": "8. Claims made for each food item",
        "question": "How many food claims have been made for each food item?",
        "sql": """
        SELECT f.Food_ID, f.Food_Name, f.Location, COUNT(c.Claim_ID) AS claim_count
        FROM food_listings f
        LEFT JOIN claims c ON c.Food_ID = f.Food_ID
        GROUP BY f.Food_ID, f.Food_Name, f.Location
        ORDER BY claim_count DESC, f.Food_Name;
        """,
    },
    {
        "title": "9. Provider with highest successful claims",
        "question": "Which provider has had the highest number of successful food claims?",
        "sql": """
        SELECT p.Provider_ID, p.Name, p.Type, p.City, COUNT(c.Claim_ID) AS completed_claims
        FROM providers p
        JOIN food_listings f ON f.Provider_ID = p.Provider_ID
        JOIN claims c ON c.Food_ID = f.Food_ID AND c.Status = 'Completed'
        GROUP BY p.Provider_ID, p.Name, p.Type, p.City
        ORDER BY completed_claims DESC, p.Name;
        """,
    },
    {
        "title": "10. Claim status percentage",
        "question": "What percentage of food claims are completed vs pending vs cancelled?",
        "sql": """
        SELECT Status,
               COUNT(*) AS claim_count,
               ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM claims), 2) AS percentage
        FROM claims
        GROUP BY Status
        ORDER BY claim_count DESC;
        """,
    },
    {
        "title": "11. Average quantity claimed per receiver",
        "question": "What is the average quantity of food claimed per receiver?",
        "sql": """
        SELECT r.Receiver_ID, r.Name, ROUND(AVG(f.Quantity), 2) AS avg_quantity_per_claim
        FROM receivers r
        JOIN claims c ON c.Receiver_ID = r.Receiver_ID
        JOIN food_listings f ON f.Food_ID = c.Food_ID
        GROUP BY r.Receiver_ID, r.Name
        ORDER BY avg_quantity_per_claim DESC;
        """,
    },
    {
        "title": "12. Meal type claimed the most",
        "question": "Which meal type is claimed the most?",
        "sql": """
        SELECT f.Meal_Type, COUNT(c.Claim_ID) AS claim_count, SUM(f.Quantity) AS related_quantity
        FROM claims c
        JOIN food_listings f ON f.Food_ID = c.Food_ID
        GROUP BY f.Meal_Type
        ORDER BY claim_count DESC, related_quantity DESC;
        """,
    },
    {
        "title": "13. Total quantity donated by each provider",
        "question": "What is the total quantity of food donated by each provider?",
        "sql": """
        SELECT p.Provider_ID, p.Name, p.Type, p.City, COALESCE(SUM(f.Quantity), 0) AS total_donated_quantity
        FROM providers p
        LEFT JOIN food_listings f ON f.Provider_ID = p.Provider_ID
        GROUP BY p.Provider_ID, p.Name, p.Type, p.City
        ORDER BY total_donated_quantity DESC;
        """,
    },
    {
        "title": "14. Expiring food in the next three days",
        "question": "Which listed food items should be distributed urgently?",
        "sql": """
        SELECT Food_ID, Food_Name, Quantity, Expiry_Date, Location, Food_Type, Meal_Type
        FROM food_listings
        WHERE date(Expiry_Date) <= date('now', '+3 day')
        ORDER BY date(Expiry_Date), Quantity DESC;
        """,
    },
    {
        "title": "15. Highest demand locations by completed claims",
        "question": "Which locations have the highest completed claim activity?",
        "sql": """
        SELECT f.Location, COUNT(c.Claim_ID) AS completed_claims, SUM(f.Quantity) AS linked_quantity
        FROM claims c
        JOIN food_listings f ON f.Food_ID = c.Food_ID
        WHERE c.Status = 'Completed'
        GROUP BY f.Location
        ORDER BY completed_claims DESC, linked_quantity DESC;
        """,
    },
]
