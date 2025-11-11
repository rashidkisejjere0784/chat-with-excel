from .analysis_tools import get_all_columns, get_distribution_of_column
from pydantic_ai import Tool

all_tools = [
    Tool(
        get_all_columns,
        takes_ctx=True,
    ),
    Tool(
        get_distribution_of_column,
        takes_ctx=True,
    ),
]