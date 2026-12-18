from datetime import datetime
import csv
import random
import sys
import argparse

FIELDNAMES = ["question", "a", "b", "c", "d", "answer"]
RESULT_FIELDNAMES = ["timestamp", "question", "correct"]
RESULTS_FILE = "results.csv"


class Question:
    """
    Represents one multiple-choice question.

    Stores the question text, 4 options, and the letter of the correct answer.
    Raises ValueError if the text is empty, there are not exactly 4 options,
    there is an empty option, or the answer is other than A-D.
    The answer is stored in uppercase.
    """

    def __init__(self, text: str, options: list[str], answer: str) -> None:
        if text.strip() == "":
            raise ValueError("Question field can not be empty")
        if len(options) != 4:
            raise ValueError("There should be 4 possible answers")
        for option in options:
            if option.strip() == "":
                raise ValueError("Options can not be empty")
        if answer.strip().upper() not in ["A", "B", "C", "D"]:
            raise ValueError("Answer must be A, B, C or D")
        self.text = text
        self.options = options
        self.answer = answer.strip().upper()

    def __str__(self) -> str:
        """Returns the question and its options as lettered lines."""
        lines = [self.text]
        for letter, option in zip("ABCD", self.options):
            lines.append(f"{letter}. {option}")
        return "\n".join(lines)

    @property
    def correct_option(self) -> str:
        """Returns the correct option's letter and text, e.g. "C. None"."""
        index = "ABCD".index(self.answer)
        return f"{self.answer}. {self.options[index]}"


def load_questions(path: str) -> list[Question]:
    """
    Reads questions from a CSV file and returns a list of Question objects.
    Exits if the file is missing, or on a bad row.
    """
    questions = []
    try:
        with open(path, encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for line, row in enumerate(reader, start=2):
                try:
                    if None in row.values() or None in row:
                        raise ValueError("Row has missing fields")
                    q = Question(
                        row["question"],
                        [row["a"], row["b"], row["c"], row["d"]],
                        row["answer"],
                    )
                except ValueError as e:
                    sys.exit(f"{path}, line {line}: {e}")
                except KeyError as e:
                    sys.exit(
                        f"{path}: missing column {e}. "
                        f"The header must be: {','.join(FIELDNAMES)}"
                    )
                questions.append(q)
    except FileNotFoundError:
        sys.exit(f"File {path} not found")
    return questions


def save_question(path: str, question: Question) -> None:
    """Saves a question to the specified CSV file"""
    with open(path, encoding="utf-8") as file:
        text = file.read()

    with open(path, "a", newline="", encoding="utf-8") as file:
        if not text.endswith("\n"):
            file.write("\n")
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writerow(
            {
                "question": question.text,
                "a": question.options[0],
                "b": question.options[1],
                "c": question.options[2],
                "d": question.options[3],
                "answer": question.answer,
            }
        )


def add_question(path: str) -> None:
    """Adds a question to the specified CSV file"""
    while True:
        text = input("Type the question's text: ")
        options = []
        for letter in "ABCD":
            options.append(input(f"Option {letter}: "))
        answer = input("Type the correct answer (A-D): ")
        try:
            q = Question(text, options, answer)
        except ValueError as e:
            print(e)
            continue
        save_question(path, q)
        print("Question added")
        break


def pick_questions(questions: list[Question], n: int) -> list[Question]:
    """
    Returns up to n unique random questions.
    Raises ValueError if n is not at least 1.
    """
    if n < 1:
        raise ValueError("Number of questions must be at least 1")
    n = min(n, len(questions))
    return random.sample(questions, n)


def check_answer(question: Question, choice: str) -> bool:
    """
    Returns True if the choice matches the correct answer.
    Case and spaces are ignored.
    """
    return choice.strip().upper() == question.answer


def score_summary(correct: int, total: int) -> str:
    """
    Returns a summary like 'You got 4 out of 5 (80%)',
    or 'No questions answered' if total is 0.
    """
    if total == 0:
        return "No questions answered"
    percent = round(correct / total * 100)
    return f"You got {correct} out of {total} ({percent}%)"


def save_results(path: str, results: list[tuple[str, bool]]) -> None:
    """Appends the results of one quiz run to the CSV file"""
    timestamp = datetime.now().isoformat(timespec="seconds")
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, RESULT_FIELDNAMES)
        if file.tell() == 0:
            writer.writeheader()
        rows = []
        for text, correct in results:
            rows.append({"timestamp": timestamp, "question": text, "correct": correct})
        writer.writerows(rows)


def count_misses(path: str) -> dict[str, int]:
    """Counts how many times a question was answered incorrectly"""
    misses = {}
    with open(path, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["correct"] == "False":
                question = row["question"]
                misses[question] = misses.get(question, 0) + 1
    return misses


def review_questions(
    questions: list[Question], misses: dict[str, int], n: int
) -> list[Question]:
    """Returns a specified number of questions for review in descending order"""
    missed = [q for q in questions if q.text in misses]
    missed.sort(key=lambda q: misses[q.text], reverse=True)
    return missed[:n]


def main() -> None:
    """Runs the quiz using the specified command-line options."""
    parser = argparse.ArgumentParser(description="Quiz yourself on Python")
    parser.add_argument(
        "--count", default=5, help="number of questions to answer", type=int
    )
    parser.add_argument(
        "--file", default="questions.csv", help="file to use in the quiz"
    )
    parser.add_argument(
        "--add", action="store_true", help="add a new question to the CSV file"
    )
    parser.add_argument(
        "--review", action="store_true", help="review missed questions from results.csv"
    )
    args = parser.parse_args()
    count = args.count
    file = args.file
    if args.add:
        load_questions(file)  # exits with a message if the file is missing or invalid
        try:
            add_question(file)
        except (EOFError, KeyboardInterrupt):
            sys.exit("\nCanceled. No questions added")
        return

    questions = load_questions(file)
    if args.review:
        try:
            misses = count_misses(RESULTS_FILE)
        except FileNotFoundError:
            sys.exit("No results yet. Take a quiz first.")
        picked = review_questions(questions, misses, count)
        if not picked:
            sys.exit("No wrong answers recorded yet.")
    else:
        try:
            picked = pick_questions(questions, count)
        except ValueError as e:
            sys.exit(str(e))

    correct = 0
    answered = 0
    results = []

    try:
        for q in picked:
            print(q)

            while True:
                choice = input("Choose an answer (A, B, C or D): ").strip().upper()
                if choice not in ["A", "B", "C", "D"]:
                    print("Please choose a valid answer: A or B or C or D ")
                else:
                    break

            answered += 1

            is_correct = check_answer(q, choice)
            results.append((q.text, is_correct))

            if is_correct:
                correct += 1
                print("Correct!\n")
            else:
                print(f"The correct answer is: {q.correct_option}\n")
    except (EOFError, KeyboardInterrupt):
        if results:
            save_results(RESULTS_FILE, results)
        sys.exit(f"\nQuiz canceled. {score_summary(correct, answered)}")

    if results:
        save_results(RESULTS_FILE, results)

    print(score_summary(correct, len(picked)))


if __name__ == "__main__":
    main()
