# Python Quiz
#### Video Demo: https://youtu.be/XtOKyQreOV4 
The demo video demonstrates v1 of the Quiz (the CS50P version)
#### Description:
This program is a command-line multiple-choice quiz for reviewing Python concepts.
When running it shows each question with A-D possible options, re-asks on invalid input, shows the correct option on a wrong answer and prints the total score at the end. It can also add questions, save results and review the ones you got wrong. You can quit with Ctrl + C or Ctrl + D and view your score so far.

## How to run
```
python project.py
python project.py --count 3
python project.py --file my_questions.csv
python project.py --file my_questions.csv --count 10
```
- `python project.py`: asks 5 questions by default

- `--count 3`: asks 3 questions

- `--file my_questions.csv`: uses specified csv file and asks 5 questions (default) or as many as the file contains if --count is larger than the number of questions.

- `--file my_questions.csv --count 10`: asks 10 questions from my_questions.csv

The `--count` and `--file` options can be combined and `-h` shows the help message.

### Adding questions
```
python project.py --add
python project.py --add --file my_questions.csv
```
- `--add`: asks for the question, the four options, and the correct answer (A-D), then appends the question to the CSV file.
Invalid input is rejected with a message and you are prompted again. The default file is `questions.csv`. Press Ctrl + C to
cancel without saving.

- `--add --file my_questions.csv`: Appends the question to the specified file, here `my_questions.csv`.

### Results
`results.csv` is created automatically, in the folder you run the program from. It contains one row per answered question with fields: `timestamp`,`question`,`correct` (True/False). `--review` reads it to find your most-missed questions. It is in .gitignore so it's not committed. 

### Reviewing questions
```
python project.py --review
python project.py --review --count 3
```
- `--review`: runs a quiz with the questions you answered incorrectly in earlier runs, starting with the most-missed. Needs `results.csv`, which records your answers from earlier quizzes. If you haven't taken a quiz yet, it tells you to take one first.

- `--review --count 3`: Sets the question limit to three at most. 

## Question file format

The CSV columns include the question (first column), the 4 possible options (columns 2 - 5), and the correct answer (column 6).
The file must start with a header row of exactly
```
question,a,b,c,d,answer
```
because `DictReader` finds the columns by those names, not by position.
Without the header every row fails.
e.g.:
```
In a regex what does [^>]* match?,Any number of characters that are not >,The start of a string followed by >,Exactly one > character,Any characters including >,a
```
If a row is invalid (empty question, empty option, missing columns, answer not A-D, missing or extra fields), the program exits displaying the appropriate message that shows the file and line number. A missing file also exits with a message. The answer letter can be in lowercase or have spaces around it.

## Running the tests

Install the dependencies once, then run the tests from the project folder:
```
python -m pip install -r requirements.txt
python -m pytest
```

## Files

- **project.py**:
  - `Question`: Class that stores and validates a question.
      - `correct_option`, a property that returns the correct option's letter and text.
  - `load_questions`: Function that turns a CSV to a list of Question objects and exits cleanly on bad input.
  - `save_question`: Function that appends one question to a CSV file.
  - `add_question`: Function that asks the user for a question, it's four options and the answer, and saves it.
  - `pick_questions`: Function that returns up to n unique random questions.
  - `check_answer`: Function that checks if the user's choice matches the answer, ignoring case and spaces.
  - `score_summary`: Function that returns the score summary, or a message that no questions were answered.
  - `save_results`: Function that appends the answered questions and whether each was correct to `results.csv`.
  - `count_misses`: Function that counts how many times each question was asnwered incorrectly in `results.csv`.
  - `review_questions`: Function that returns up to n of the missed questions, most-missed first. 
  - `main`: The main function that handles the options (file, count, add, review), runs the quiz loop and saves the results. If the user presses Ctrl + C/D, the answers so far are saved and the current score is displayed.

- **test_project.py**: Tests the `Question` class and the helper functions, including loading, saving, results and review. `main` isn't tested.

- **questions.csv**: CSV file containing the default 15 question set.

- **requirements.txt**: Only contains pytest, needed to run the tests, since the program itself only uses the standard library.

## Design choices

- **Multiple choice vs typed answers**: I decided to use multiple choice answers as typed answers need exact matching (spelling, spaces, synonyms etc.) and are much harder to validate and less reliable than letters which are easy to test.

- **Errors raised vs exiting**: I decided to have the helper functions raise exceptions rather than exit the program. For example, `pick_questions` raises a `ValueError` when asked for fewer than one question. This keeps each function reusable and easy to test with `pytest.raises`. The functions that "talk" to the user, `main` and `load_questions`, catch these errors and exit with a short, readable message instead of a traceback.

- **Validation in `Question.__init__`**: with `--file`, users can bring their own CSVs. Checking at load time with the line number is a better option than running into an unexpected failure mid-quiz. Also each `Question` gets checked in one place, whether it comes from a CSV or is created directly (as in the tests)

## Limitations and future work

- One question per --add run
- The review list does not shrink after you answer correctly
- Results are not tracked per user yet (all answers go into one results.csv)
- Possible additions:
    - Discord (or other social media) integration

## Acknowledgements

- Used Claude for coding hints and review while writing it, and for drafting the default question set.
