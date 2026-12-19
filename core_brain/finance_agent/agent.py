from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from app.core.config import settings
from langchain.agents import create_agent

from core_brain.prompts.finance_prompt import FINANCE_SYSTEM_PROMPT, TITLE_GENERATION_PROMPT
from core_brain.tools.transaction_tool import make_transaction_tools
from core_brain.tools.budget_tool import make_budget_tools

model = init_chat_model(
    "openai/gpt-oss-120b",
    model_provider="groq",
    api_key=settings.groq_api_key,
    temperature=0,
)


async def chat_with_finance_agent(messages: list, user_id: str):
    agent = create_agent(
        model=model,
        tools=make_transaction_tools(user_id) + make_budget_tools(user_id),
    )

    try:
        async for event in agent.astream_events({"messages": messages}, version="v2"):
            kind = event["event"]
            if kind == "on_tool_start":
                print(f"[TOOL CALL] {event['name']} -> {event['data'].get('input', {})}")
            elif kind == "on_tool_end":
                print(f"[TOOL RESULT] {event['name']} -> {event['data'].get('output', '')}")
            elif kind == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                # only stream content that is NOT a tool call
                if chunk.content and not chunk.tool_calls and not chunk.tool_call_chunks:
                    yield chunk.content
    except Exception as e:
        print(f"[AGENT ERROR] {type(e).__name__}: {e}")
        yield f"Sorry, something went wrong: {str(e)}"

async def generate_thread_title_agent(user_message: str) -> str:
    prompt = [
        SystemMessage(content=TITLE_GENERATION_PROMPT),
        HumanMessage(content=user_message),
    ]
    response = await model.ainvoke(prompt)
    return response.content.strip().strip('"\'')

