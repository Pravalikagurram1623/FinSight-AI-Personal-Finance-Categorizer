import pandas as pd


CATEGORY_KEYWORDS = {
    "Food": [
        "swiggy",
        "zomato",
        "restaurant",
        "food",
        "cafe",
        "dominos",
        "pizza",
        "hotel"
    ],

    "Shopping": [
        "amazon",
        "flipkart",
        "dmart",
        "shopping",
        "myntra",
        "ajio",
        "mall"
    ],

    "Transport": [
        "uber",
        "ola",
        "irctc",
        "train",
        "bus",
        "metro",
        "petrol",
        "fuel",
        "rapido"
    ],

    "Bills": [
        "electricity",
        "electricity bill",
        "water bill",
        "gas bill",
        "recharge",
        "internet",
        "wifi",
        "mobile bill",
        "phone bill",
        "netflix"
    ],

    "Education": [
        "college",
        "school",
        "university",
        "course",
        "tuition",
        "education",
        "fees",
        "udemy",
        "coursera"
    ],

    "Healthcare": [
        "medical",
        "medicine",
        "pharmacy",
        "hospital",
        "doctor",
        "health"
    ],

    "Savings": [
        "savings",
        "investment",
        "mutual fund",
        "deposit",
        "fd",
        "recurring deposit"
    ]
}


def categorize_transaction(description):
    """
    Categorize a transaction based on keywords
    found in its description.
    """

    if pd.isna(description):
        return "Other"

    description = str(description).lower().strip()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in description:
                return category

    return "Other"