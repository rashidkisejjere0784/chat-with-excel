import re
import json


def extract_charts_from_text(text: str):
    """
    Extracts chart code blocks like:
    ```bar chart
    [ {...}, {...} ]
    ```
    Returns list of (chart_type, data_json, cleaned_text)
    """
    pattern = re.compile(
        r"```(bar chart|line chart|pie chart|scatter plot|scatter)\s*\n(.*?)\n```",
        re.DOTALL | re.IGNORECASE
    )
    matches = pattern.findall(text)

    charts = []
    for chart_type, json_str in matches:
        try:
            data = json.loads(json_str.strip())
            charts.append((chart_type.lower(), data))
        except Exception as e:
            continue

    # Remove chart code blocks from text for display
    cleaned_text = pattern.sub("", text).strip()
    return charts, cleaned_text