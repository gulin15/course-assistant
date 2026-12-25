import os

from tools import *
from dotenv import load_dotenv
from google import genai
from  google.genai import types


load_dotenv()# searches GOOGLE_API_KEY


tools = [
    {
        "name": "get_today",
        "description": "returns today's date in format YYYY-MM-DD. "
                       "used when the user mentions date without year or relative time (next month, this week),"
                       "when calculating a deadline's date for assignments"
    },
    {
        "name": "get_courses",
        "description": "returns list of all courses. "
                       "each course includes: name, lecturer, amount of credits it's valued by"
                       "used when user needs to see a list of all his courses"
                       "or before adding an assignment to a specific course"
    },
    {
        "name": "get_assignments",
        "description": "returns list of assignments related to the course name given as a parameter. "
                       "each assignment includes: course name, title, its due date and weight as a percentage from the course's 100%"
                       "used when user needs to see all assignments in a specific course"
                       "or when the user wants to see a list of all assignments in all courses (repeat get_assignments for each course)",
        "parameters": {
            "type": "object",
            "properties": {
                "course_name": {
                    "type": "string",
                    "description": "The exact name of the course (from get_courses).",
                }
            },
            "required": ["course_name"]
        }
    }

]

tool_impls = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments
}


client = genai.Client()


def run_with_tools(user_message: str) -> str:
  messages = [{"role": "user", "parts": [{"text": user_message}]}]

  while True:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[types.Tool(function_declarations=tools)],
            max_output_tokens=1024,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        ),
    )

    candidate = response.candidates[0]
    print(f"1- stop reason: {candidate.finish_reason}")
    print(f"2- input tokens: {response.usage_metadata.prompt_token_count}")

    has_tool_call = any(part.function_call for part in candidate.content.parts)
    if not has_tool_call:
      return "".join(part.text for part in candidate.content.parts if part.text)

    print(f"3- response.content: {candidate.content.parts}")
    messages.append(
        {"role": "model", "parts": candidate.content.parts}
    )

    tool_results = []
    for part in candidate.content.parts:
      if part.function_call:
        call = part.function_call
        args = call.args or {}
        print(f"  -> calling {call.name}({args})")
        result = tool_impls[call.name](**args)
        tool_results.append({
            "function_response": {
                "name": call.name,
                "response": {"result": result},
            }
        })

    messages.append({"role": "user", "parts": tool_results})

def main():
    print(run_with_tools("what courses do I learn?"))
    #print(run_with_tools("how many assigments do I have in all courses?"))

if __name__ == "__main__":
    main()