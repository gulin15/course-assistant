import asyncio

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()                  # read GOOGLE_API_KEY from .env
client = genai.Client()

MODEL = "gemini-3.5-flash-lite"


async def run_with_mcp(user_message: str):
    async with streamable_http_client("http://localhost:8001/mcp") as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()

            # 1. Discover tools automatically and turn them into Gemini declarations
            mcp_tools = (await session.list_tools()).tools
            declarations = [
                types.FunctionDeclaration(
                    name=t.name,
                    description=t.description,
                    parameters_json_schema=t.input_schema
                )
                for t in mcp_tools
            ]
            config = types.GenerateContentConfig(
                tools=[types.Tool(function_declarations=declarations)],
                max_output_tokens =1024
            ) #config for gemini. anthropic dont need
            print(f"User: {user_message}\n")

            contents = [types.Content(role="user", parts=[types.Part(text=user_message)])]

            # 2. Agentic loop
            while True:
                response = await client.aio.models.generate_content(
                    model=MODEL,
                    contents=contents,
                    config=config
                )

                # 3. If the LLM wants to call tools
                if response.function_calls:
                    tool_results = []

                    for call in response.function_calls:
                        print(f"  -> {call.name}")
                        result = await session.call_tool(call.name, call.args or {})
                        res = ""
                        for content in result.content:
                            res += content.text + "\n"

                        tool_results.append(
                            types.Part.from_function_response(
                                name=call.name,
                                response={"result": res}
                            )
                        )

                    # Add the model's turn + tool results to the history
                    contents.append(response.candidates[0].content)
                    contents.append(types.Content(role="user", parts=tool_results))

                # 4. Final answer
                else:
                    print(f"\nLLM: {response.text}")
                    break


if __name__ == "__main__":
    asyncio.run(run_with_mcp("what courses do I learn?"))
    asyncio.run(run_with_mcp("Which assignments do I have in course Data structures?"))