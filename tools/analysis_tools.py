import pandas as pd
from pydantic_ai import RunContext

def get_all_columns(ctx: RunContext[str]) -> list:
    """Extract and return all column names from the provided file."""
    # check if the file is a CSV or Excel based on the extension
    if ctx.deps.endswith('.csv'):
        df = pd.read_csv(ctx.deps)
    elif ctx.deps.endswith('.xlsx'):
        df = pd.read_excel(ctx.deps)
    else:
        df = pd.read_json(ctx.deps)
        
    return df.columns.tolist()


def get_distribution_of_column( ctx: RunContext[tuple], column_name : str) -> dict:
    """Return the distribution of values in a specified column.
    Args:
        column_name (str): The column name to analyze.
    
    """
    file_path = ctx.deps
    # check if the file is a CSV or Excel based on the extension
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith('.xlsx'):
        df = pd.read_excel(file_path)
    else:
        df = pd.read_json(file_path)
        
    distribution = df[column_name].value_counts(normalize=True).to_dict()
    return distribution