from tools import *
from dotenv import load_dotenv
from google import genai
from google.genai import types

API_KEY = "GEM_KEY"
load_dotenv()

tools = [
    {
        "name": "get_today",
        "description": "returns todays date in format YYYY-MM-DD."
                       "used when the user mentions date without year or relative time (next month, this week),"
                       "when calculating a deadline's date for assignments"
    },
    {
        "name": "get_courses",
        "description": "returns list of all courses."
                       "each course includes: name, lecturer, amount of credits its valued by"
                       "used when user needs to see a list of all his courses"
                       "or before adding an assignment to a specific course"
    },
    {
        "name": "get_assignments",
        "description": "returns list of assignments related to the course name given as a parameter."
                       "each assignment includes: course name, title, its due date and weight as a prcentage from the course's 100%"
                       "used when user needs to see all assignments in a specific course"
                       "or when the user wants to see a list of all assignments in all courses (repeat get_assignments for each course)",
        "parameters": {
            "type": "object",
            "properties": {
                "course_name": {
                    "type": "string"
                }
            },
            "required": ["course_name"]
        }
    }

]

tool_impls = {
    "get_todays_date": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments
}

client = genai.Client()

def run_with_tools(user_message:str) -> str:
    contents = [types.Content(role = "user", parts = [types.Part(text=user_message)])]

    while True:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                tools=tools,
                max_output_tokens =1024,
                automatic_function_calling = types.AutomaticFunctionCallingConfig(disable=True),
            ),
        )

        print(f"1- stop reason: {response.candidates[0].finish_reason}")
        if not response.function_calls:
            return response.text

        print(f"2- response.content: {response.function_calls}")

        contents.append(response.candidates[0].content)

        tool_results = []
        for call in response.function_calls:
