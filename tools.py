import json
from datetime import date
from pathlib import Path
def get_today() -> str:
    '''returns today's date in format YYYY-MM-DD
    used when the user mentions date without year or relative time (next month, this week)
    when calculating a deadline's date for assignments because LLM doesnt know today's date
    '''
    return date.today().isoformat()

def get_courses() -> list:
    path = Path(__file__).parent / "data" / "courses.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data


def main():
    print(get_courses())



if __name__ == "__main__":
    main()