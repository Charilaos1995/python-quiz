# Python Quiz
#### Video Demo: https://youtu.be/XtOKyQreOV4
#### Description:
This program is a command-line multiple-choice quiz for reviewing Python concepts.
When running it shows each question with A-D possible options, re-asks on invalid input, shows the correct option on a wrong answer and prints the total score at the end. The user can quit with Ctrl + C or Ctrl + D and view their score so far.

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
If a row is invalid (empty question, missing columns, answer not A-D), the program exits displaying the appropriate messag that shows the file and line number. A missing file also exits with a message. The answer letter can be in lowercase or have spaces around it.

## Files

- **project.py**:
  - `Question`: Class that stores and validates a question.
      - `correct_option`, a property that returns the correct option's letter and text.
  - `load_questions`: Function that turns a CSV to a list of Question objects and exits cleanly on bad input.
  - `pick_questions`: Function that returns up to n unique random questions.
  - `check_answer`: Function that checks if the the answer matches the user's choice, ignoring case and spaces.
  - `score_summary`: Function that returns the score summary, or a message that no questions were answered.
  - `main`: The main function that runs the quiz loop based on the provided options (file, count); exits if the user presses Ctrl + C/D and still displays the currect score.

- **test_project.py**: Tests the `Question` class and the 4 helper functions, `main` isn't tested.

- **questions.csv**: CSV file containing the default 15 question set.

- **requirements.txt**: Only contains pytest, needed to run the tests, since the program itself only uses the standard library.

## Design choices

- **Multiple choice vs typed answers**: I decided to use multiple choice answers as typed answers need exact matchiing (spelling, spaces, synonyms etc.) and are much harder to validate and less reliable than letters which are easy to test.

- **Errors raised vs exiting**: I decided to have the helper functions raise exceptions rather than exit the program. For example, `pick_questions` raises a `ValueError` when asked for fewer than one question. This keeps each function reusable and easy to test with `pytest.raises`. The functions that "talk" to the user, `main` and `load_questions`, catch these errors and exit with a short, readable message instead of a traceback.

- **Validation in `Question.__init__`**: with `--file`, users can bring their own CSVs. Checking at load time with the line number is a better option than running into an unexpected failure mid-quiz. Also each `Question` gets checked in one place, whether it comes from a CSV or is created directly (as in the tests)

## Limitations and future work

- Questions can only be added by editing the CSV file.
- The program does not keep track of which questions the user got wrong.
- Possible additions:
    - An `--add` mode for adding questions directly through the program.
    - Saving the quiz results to a separate file.
    - Discord (or other social media) integration.

## Acknowledgements

- Used Claude for coding hints and review while writing it, and for drafting the default question set.
