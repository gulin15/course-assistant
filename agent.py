from dotenv import load_dotenv
from langchain.agents import create_agent

import asyncio
from langchain.mcp import MCPAdapter

import sys
from pathlib import Path

load_dotenv()

MODEL = "google_genai:gemini-3.5-flash-lite"
SERVER_SCRIPT = Path(__file__).parent /"mcp_server.py"

SERVER_CONFIG = {
    "mcpServers": {
        "courses": {
            "command": sys.executable,               # the Python of the current venv
            "args": [str(SERVER_SCRIPT), "stdio"],
        }
    }
}

async def run_with_mcp():
    # The agent is built and used INSIDE the block, while the connection is open
    async with MCPAdapter(SERVER_CONFIG) as adapter:
        tools = await adapter.list_tools()

    agent = create_agent(
        model=MODEL,
        tools= tools,
        system_prompt="You are a smart course assistant. Use the tools to answer the user's requests/questions."
                    "Don't add an already existing course, and don't add an assignment to a course that doesn't exist."
    )
    messages = []
    while True:
        user_input = input("Enter your request: ")
        if user_input.strip().lower() == "exit":
            break;

        messages.append({"role": "user", "content": user_input})
        print(f"(sending {len(messages)} messages to the agent)")
        result = await agent.ainvoke({"messages": messages})
        for msg in result["messages"]:
            if msg.type == "ai" and msg.tool_calls:
                for call in msg.tool_calls:
                    print(call["name"], call["args"])

        print(f"LLM: {result['messages'][-1].text}")

test_prompts = ["Which courses do I learn?",
                "Add course Sports, lecturer Dr. David Shteter, 2 credits",
                "Add to course Sports Assigment 'Homework 1' that's due to 15.1, weight 10",
                "Add course Sports again",
                "Add to course OS Assigment 'Exercise 1' that's due to 20.1, weight 5",
                "What do I need to submit in the next month?"
]


if __name__ == "__main__":
    asyncio.run(run_with_mcp())