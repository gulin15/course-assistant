from dotenv import load_dotenv
from langchain.agents import create_agent

import asyncio
from langchain.mcp import MCPAdapter

load_dotenv()
async def run_with_mcp():
    # The agent is built and used INSIDE the block, while the connection is open
    async with MCPAdapter("http://localhost:8001/mcp") as adapter:
        tools = await adapter.list_tools()

    agent = create_agent(
        model="google_genai:gemini-3.5-flash-lite",
        tools= tools,
        system_prompt="You are a smart course assistant. Use the tools to answer the user's requests/questions."
                    "Don't add an already existing course, and don't add an assignment to a course that doesn't exist."
    )
    for task_prompt in test_prompts:
        print(f"\nUser: {task_prompt}")
        result = await agent.ainvoke({"messages": [{"role": "user", "content": task_prompt}]})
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