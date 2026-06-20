from langchain_ollama import ChatOllama
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate

from tools.file_tools import read_project_file


model = ChatOllama(
    model="qwen3.5:9b-mlx",
    temperature=0
)


tools = [
    read_project_file
]


prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
            Tu es un ingénieur logiciel senior.

            Tu peux utiliser des outils
            pour analyser un projet.
            """
        ),
        (
            "human",
            "{input}"
        ),
        (
            "placeholder",
            "{agent_scratchpad}"
        ),
    ]
)


agent = create_tool_calling_agent(
    model,
    tools,
    prompt
)


agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True
)


def ask_agent(question):

    result = agent_executor.invoke(
        {
            "input": question
        }
    )

    return result["output"]