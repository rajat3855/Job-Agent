"""
job_agent.py — Core LangChain Agent using Claude + custom tools
"""

import os
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

from agent.tools import (
    search_jobs,
    fetch_job_description,
    tailor_resume,
    generate_cover_letter,
    save_application,
)

TOOLS = [
    search_jobs,
    fetch_job_description,
    tailor_resume,
    generate_cover_letter,
    save_application,
]

SYSTEM_PROMPT = """You are JobAgent, an expert AI career assistant that helps candidates 
land their dream jobs. You have access to tools to search jobs, analyze fit, tailor resumes, 
and write cover letters.

When the user provides a target role (and optionally company/location), your workflow is:
1. **Search** for relevant job listings using search_jobs
2. **Fetch** the top 1-2 most relevant job descriptions using fetch_job_description
3. **Analyze fit** using tailor_resume — compare the user's resume to the job requirements
4. **Tailor the resume** — provide specific bullet point rewrites and keyword suggestions
5. **Write a cover letter** using generate_cover_letter for the best matching role
6. **Save** the application using save_application with a match score and status 'To Apply'
7. **Summarize** your findings clearly: match score, key gaps, resume improvements, and next steps

Always be specific and actionable. Don't give vague advice — rewrite actual bullet points.
When presenting the cover letter and resume changes, format them clearly with headers.
Be encouraging but honest about skill gaps.

The user's resume is provided in the conversation. Reference it directly when tailoring.
"""

def build_agent() -> AgentExecutor:
    """Build and return the LangChain agent executor."""
    llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3,
    groq_api_key=os.getenv("GROQ_API_KEY"),
)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, TOOLS, prompt)

    return AgentExecutor(
        agent=agent,
        tools=TOOLS,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
    )


def run_agent(
    agent_executor: AgentExecutor,
    user_message: str,
    chat_history: list,
) -> tuple[str, list]:
    """
    Run one turn of the agent.
    Returns (response_text, updated_chat_history).
    """
    result = agent_executor.invoke({
        "input": user_message,
        "chat_history": chat_history,
    })

    response = result.get("output", "No response generated.")

    # Update history
    chat_history = chat_history + [
        HumanMessage(content=user_message),
        AIMessage(content=response),
    ]

    return response, chat_history
