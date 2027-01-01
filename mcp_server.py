import json
from datetime import date, timedelta
from pathlib import Path
from mcp.server import MCPServer

import sys

mcp = MCPServer("CourseAssistant")

def _course_exists(course_name: str) -> bool:
    path = Path(__file__).parent / "data" / "courses.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    result = any(c["name"] == course_name for c in data)

    if (result):
        return True
    return False



@mcp.tool()
def get_today() -> str:
    '''
   returns today's date in format YYYY-MM-DD.
    used when the user mentions date without year or relative time (next month, this week),
    when calculating a deadline's date for assignments
    :return: today's date in format YYYY-MM-DD
    '''
    return date.today().isoformat()

@mcp.tool()
def get_courses() -> list:
    '''
    returns list of all courses.
    each course includes: name, lecturer, amount of credits it's valued by
    used when user needs to see a list of all his courses
    or before adding an assignment to a specific course
    :return: list of all courses
    '''
    path = Path(__file__).parent / "data" / "courses.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data

@mcp.tool()
def get_assignments(course_name: str) -> list:
    '''
    returns list of assignments related to the course name given as a parameter.
    each assignment includes: course name, title, its due date and weight as a percentage from the course's 100%
    used when user needs to see all assignments in a specific course
    or when the user wants to see a list of all assignments in all courses (repeat get_assignments for each course)
    :param course_name: name of course we want to get all assignments for
    :return: list of courses that have course_name as their 'name'
    '''
    path = Path(__file__).parent / "data"/ "assignments.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
        res = [a for a in data if a["course"] == course_name]
    return res

@mcp.tool()
def get_upcoming_deadlines(days: int) -> list:
    '''
    used when user needs to see his upcoming deadlines
    :param days: amount of days added to today's date that symbolize end of filter range
    :return:list of assignments that have a due date in the range
    '''
    today = date.today()
    range_end = today + timedelta(days)
    path = Path(__file__).parent / "data" / "assignments.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
        res = [a for a in data if today <= date.fromisoformat(a["due"]) <= range_end]
    return res

@mcp.tool()
def add_course(name:str, lecturer:str, credits:float) -> str:
    '''
    used when user wants to add a new course,
    course won't be added if it is already exists
    :param name:  courses name
    :param lecturer: the courses lecturer
    :param credits: the course's credits
    :return: a string that contains the function's success or failure msg
    '''
    if not name.strip():
        return "Error: name can't be empty"
    if not lecturer.strip():
        return "Error: lecturer can't be empty"
    if not isinstance(credits, (int,float)) or credits <= 0:
        return "Error: credits must be a number greater than zero"

    path = Path(__file__).parent / "data" / "courses.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    result =  any(c["name"] == name for c in data)

    if(result):
        return "Error: Course already exists"

    data.append({"name": name, "lecturer": lecturer, "credits": credits})

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f,ensure_ascii=False, indent=2)

    return "course added."

@mcp.tool()
def add_assignment(course_name:str, title:str, due_date:str, weight:float) -> str:
    '''
    used when a user wants to add a new assignment to a course,
    assignment will be added only if it belongs to existing course
    :param course_name: name of course that the assignment is in
    :param title: title of the assignment
    :param due_date: date of when is the assignment due
    :param weight: the weight of the assignment in the course
    :return: a string that contains the function's success or failure msg
    '''
    if not course_name.strip():
        return "Error: course's name can't be empty"
    if not title.strip():
        return "Error: title can't be empty"
    try:
        date.fromisoformat(due_date)
    except ValueError:
        return "Error: due date must be valid and in correct format YYYY-MM-DD"

    if not isinstance(weight, (int,float)) or weight <= 0 or weight > 100:
        return "Error: weight must be a positive number no greater than 100"


    path = Path(__file__).parent / "data" / "assignments.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    result = _course_exists(course_name)
    if not(result):
        return "Error: Assignment belongs to non-existing course"

    total = sum(a["weight"] for a in data if a["course"] == course_name)
    if total + weight > 100:
        return "Error: total weight of course is over 100"

    data.append({"course": course_name, "title": title, "due": due_date, "weight": weight})

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f,ensure_ascii=False, indent=2)

    return "assignment added."

@mcp.tool()
def add_note(course_name:str, note:str) -> str:
    '''
    used when a user wants to add a new note to a course,
    note will be added only if it belongs to existing course
    :param course_name: the name of the course that the note is in
    :param note:the note about the course
    :return: a string that contains the function's success or failure
    '''
    if not course_name.strip():
        return "Error: course's name can't be empty"
    if not note.strip():
        return "Error: note can't be empty"

    result = _course_exists(course_name)
    if not(result):
        return "Error: course doesn't exist"

    path = Path(__file__).parent / "data" / "notes.json"
    if path.exists():
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = []
    data.append({"course": course_name, "note": note})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f,ensure_ascii=False, indent=2)

    return "note added."


if __name__ == "__main__":
    transport = sys.argv[1] if len(sys.argv) > 1 else "streamable-http"
    if transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host="localhost", port=8001)