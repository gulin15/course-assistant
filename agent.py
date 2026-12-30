
from dotenv import load_dotenv
from langchain.agents import create_agent
from mcp_server import (
    get_today, get_courses, get_assignments, get_upcoming_deadlines,
    add_course, add_assignment, add_note,
)

load_dotenv()

agent = create_agent(
    model="google_genai:gemini-3.5-flash-lite",
    tools=[get_today,get_courses, get_assignments, get_upcoming_deadlines,
           add_course, add_assignment, add_note],
    system_prompt="You are a smart course assistant. Use the tools to answer the user's requests/questions."
                  "Don't add an already existing course, and don't add an assignment to a course that doesn't exist."
)

test_prompts = [#"Which courses do I learn?",
                #"Add course Ethics, lecturer Dr. David Shteter, 2 credits",
                #"Add to course Ethics Assigment 'Homework 1' that's due to 15.1, weight 10",
                #"Add course Ethics again",
                #"Add to course OS Assigment 'Exercise 1' that's due to 20.1, weight 5"
                #"What do I need to submit in the next month?"
                "What are the assignments in the course AI-Driven Programming?",
                "And when do I need to submit the first one?"
]



def main():
    for task_prompt in test_prompts:
        print(f"\nUser: {task_prompt}")
        result = agent.invoke({"messages": [{"role": "user",
                                             "content": task_prompt}]})
        for msg in result["messages"]:
            if msg.type == "ai" and msg.tool_calls:
                for call in msg.tool_calls:
                    print(call["name"], call["args"])

        print(f"LLM: {result['messages'][-1].text}")


if __name__ == "__main__":
    main()