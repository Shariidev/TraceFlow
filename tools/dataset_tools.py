
from pathlib import Path

import pandas as pd


DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "customer_feedback.csv"
)


def load_dataset() -> dict:
    """Load the customer feedback dataset."""

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH)

    return {
        "data": df.to_dict(orient="records"),
        "row_count": len(df),
        "columns": list(df.columns),
    }


def validate_data(data: list[dict]) -> dict:
    """Validate the loaded feedback records."""

    if not data:
        raise ValueError("Dataset is empty.")

    required_columns = {
        "feedback_id",
        "feedback",
        "rating",
    }

    actual_columns = set(data[0].keys())

    missing_columns = required_columns - actual_columns

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    for row in data:

        if not str(row["feedback"]).strip():
            raise ValueError(
                f"Empty feedback found for ID {row['feedback_id']}"
            )

        rating = int(row["rating"])

        if rating < 1 or rating > 5:
            raise ValueError(
                f"Invalid rating for ID {row['feedback_id']}"
            )

    return {
        "valid": True,
        "data": data,
        "row_count": len(data),
        "message": "Dataset validation successful.",
    }
