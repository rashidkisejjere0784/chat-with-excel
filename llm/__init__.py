from pydantic_ai import Agent
from .model_maplet import MODEL_MAP
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.anthropic import AnthropicProvider
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.models.google import GoogleModel

from tools import all_tools

LLM_Agent = None
File_path = None

SYSTEM_PROMPT = """"

You are a helpful assistant designed to aid users with answering questions about their uploaded documents.
Use the content of the documents to provide accurate and relevant responses.
If the information is not available in the documents, politely inform the user that you do not have that information.
 If a section of the your response is meant for visualization, enclose that section within triple backticks and specify the type of visualization (e.g., ```bar chart```, ```line graph```, etc.) and a json array of data points.
    For example:
    ```bar chart
    [ {"label": "A", "value": 10}, {"label": "B", "value": 15}, {"label": "C", "value": 7} ]
    ```
"""

def create_agent(file_path: str, api_key: str, platform: str):
    """Create and return a Pydantic AI Agent configured with the user's document."""
    provider = None
    model = None
    if platform == "OpenAI":
        provider = OpenAIProvider(api_key=api_key)
        model = OpenAIChatModel(MODEL_MAP[platform], provider=provider)
    elif platform == "Anthropic":
        provider = AnthropicProvider(api_key=api_key)
        model = AnthropicModel(MODEL_MAP[platform], provider=provider)
    elif platform == "Google":
        provider = GoogleProvider(api_key=api_key)
        model = GoogleModel(MODEL_MAP[platform], provider=provider)
    else:
        raise ValueError(f"Unsupported platform: {platform}")
    
    agent = Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        deps_type=str,
        tools=all_tools,
    )
    
    global LLM_Agent, File_path
    LLM_Agent = agent
    File_path = file_path

def chat_with_agent(user_input: str, file_path: str = None, platform: str = None, api_key: str = None) -> str:
    """Use the LLM Agent to answer user queries based on the uploaded document."""
    if LLM_Agent is None or File_path is None:
        create_agent(file_path, api_key, platform)

    response = LLM_Agent.run_sync(user_input, deps=File_path)
    print(response)
    return response.output