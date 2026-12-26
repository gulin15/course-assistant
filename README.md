# Course Assistant

A smart course assistant managed in natural language. An LLM (Google Gemini) uses tools to read and update courses, assignments and notes, stored as JSON files in the `data/` folder.


## Setup

1. Clone the repository and enter the folder:
   ```
   git clone <repo-url>
   cd course-assistant
   ```

2. Create and activate a virtual environment:
   ```
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root (you can copy `.env.example`) and add your key:
   ```
   GOOGLE_API_KEY=your-key-here
  

## Running

**Test the tools directly (no LLM):**
```
python tools.py
```
run in main in tne end if the file
(like the example in main)

**Manual tool-calling loop (stage 2):**
```
python manual_loop.py
```
Prints, for every round: the finish reason, the tools the model requested, and the number of input tokens.

run in main in tne end if the file
(like the example in main)


**LangChain agent (stages 3-6):**
```
python agent.py
```
Runs the test requests one by one, and prints the tools called in order and the agent's answer for each request.

After running, open the files in `data/` to see what was actually saved.

if you want to add prompts and check, add to test_prompts and run

# Notes
- notes.json is only created locally and isn't found in the git repository