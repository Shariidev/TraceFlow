from core.tool_registry import ToolRegistry
from tools.dataset_tools import load_dataset, validate_data
from tools.analysis_tools import categorize_feedback, calculate_statistics


def build_registry():
    registry = ToolRegistry()

    registry.register(
        "load_dataset",
        "Load the customer feedback dataset.",
        load_dataset,
    )

    registry.register(
        "validate_data",
        "Validate feedback records. Requires data (list of records).",
        validate_data,
    )

    registry.register(
        "categorize_feedback",
        "Categorize feedback records. Requires data (list of records).",
        categorize_feedback,
    )

    registry.register(
        "calculate_statistics",
        "Calculate feedback statistics. Requires data and category_counts.",
        calculate_statistics,
    )

    return registry


def get_tool_descriptions(registry):
    descriptions = []

    for tool in registry.list_tools():
        descriptions.append({
            "name": tool.name,
            "description": tool.description,
        })

    return descriptions