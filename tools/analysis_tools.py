
from collections import Counter


CATEGORY_KEYWORDS = {
    "Delivery": [
        "delivery", "delayed", "late", "shipping",
        "tracking", "arrived after",
    ],
    "Product Quality": [
        "quality", "damaged", "broken", "defective",
        "packaging", "replacement",
    ],
    "Refund": [
        "refund", "reimbursement",
    ],
    "Customer Support": [
        "support", "customer service", "responded",
        "response", "rude", "helpful", "unhelpful",
    ],
}


def categorize_feedback(data: list[dict]) -> dict:
    """Categorize customer feedback using keyword rules."""

    categorized_records = []

    for row in data:
        text = str(row["feedback"]).lower()

        matched_categories = []

        for category, keywords in CATEGORY_KEYWORDS.items():

            if any(keyword in text for keyword in keywords):
                matched_categories.append(category)

        if not matched_categories:
            matched_categories = ["Other"]

        categorized_records.append({
            **row,
            "categories": matched_categories,
        })

    counts = Counter()

    for row in categorized_records:
        for category in row["categories"]:
            counts[category] += 1

    return {
        "categorized_data": categorized_records,
        "category_counts": dict(counts),
        "categorized_count": len(categorized_records),
    }


def calculate_statistics(
    data: list[dict],
    category_counts: dict,
) -> dict:
    """Calculate overall feedback statistics."""

    if not data:
        raise ValueError("Cannot calculate statistics on empty data.")

    ratings = [int(row["rating"]) for row in data]

    rating_distribution = dict(
        sorted(Counter(ratings).items())
    )

    average_rating = sum(ratings) / len(ratings)

    positive_count = sum(1 for rating in ratings if rating >= 4)
    negative_count = sum(1 for rating in ratings if rating <= 2)
    neutral_count = sum(1 for rating in ratings if rating == 3)

    most_common_category = (
        max(category_counts, key=category_counts.get)
        if category_counts
        else None
    )

    return {
        "total_feedback": len(data),
        "average_rating": round(average_rating, 2),
        "rating_distribution": rating_distribution,
        "positive_count": positive_count,
        "negative_count": negative_count,
        "neutral_count": neutral_count,
        "most_common_category": most_common_category,
        "category_counts": category_counts,
    }
