import pytest
from project import (
    Question,
    check_answer,
    score_summary,
    pick_questions,
    load_questions,
    save_question,
    save_results,
    count_misses,
    review_questions
)

questions = [
    Question("Q1", ["a1", "b1", "c1", "d1"], "A"),
    Question("Q2", ["a2", "b2", "c2", "d2"], "B"),
    Question("Q3", ["a3", "b3", "c3", "d3"], "C"),
]


def test_check_answer():
    q = Question(
        "What does list.append(x) return?",
        ["The updated list", "A new list", "None", "The appended item"],
        "c",
    )

    assert check_answer(q, "C")
    assert check_answer(q, "c")
    assert check_answer(q, " c ")
    assert not check_answer(q, "a")


def test_score_summary():
    assert score_summary(4, 5) == "You got 4 out of 5 (80%)"
    assert score_summary(2, 3) == "You got 2 out of 3 (67%)"
    assert score_summary(0, 5) == "You got 0 out of 5 (0%)"
    assert score_summary(5, 5) == "You got 5 out of 5 (100%)"
    assert score_summary(0, 0) == "No questions answered"


def test_pick_questions():
    picked = pick_questions(questions, 2)
    assert len(set(picked)) == len(picked)
    assert len(picked) == 2
    picked2 = pick_questions(questions, 100)
    assert len(picked2) == 3


def test_pick_questions_invalid():
    with pytest.raises(ValueError):
        pick_questions(questions, 0)
    with pytest.raises(ValueError):
        pick_questions(questions, -1)


def test_question():
    with pytest.raises(ValueError):
        Question("Q", ["a", "b", "c", "d"], "e")
    with pytest.raises(ValueError):
        Question("", ["a", "b", "c", "d"], "A")
    with pytest.raises(ValueError):
        Question("Q", ["a", "b", "c"], "A")
    with pytest.raises(ValueError):
        Question("Some text", ["a", "", "c", "d"], "A")
    with pytest.raises(ValueError):
        Question("Some text", ["a", " ", "c", "d"], "A")

    q = Question(
        "What does list.append(x) return?",
        ["The updated list", "A new list", "None", "The appended item"],
        "c",
    )
    assert q.answer == "C"

    assert questions[2].correct_option == "C. c3"


def test_load_questions():
    with pytest.raises(SystemExit):
        load_questions("nope.csv")

    assert len(load_questions("questions.csv")) == 15


def test_load_questions_missing_field(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("question,a,b,c,d,answer\nQ,a,b,c\n")
    with pytest.raises(SystemExit):
        load_questions(str(path))


def test_load_questions_extra_fields(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("question,a,b,c,d,answer\nQ,a,b,c,d,A,extra\n")
    with pytest.raises(SystemExit):
        load_questions(str(path))


def test_save_question(tmp_path):
    path = tmp_path / "q.csv"
    path.write_text(
        "question,a,b,c,d,answer\nWhat does list.append(x) return?,The updated list,A new list,None,The appended item,c"
    )

    q = Question("Another question?", ["w", "x", "y", "z"], "b")
    save_question(str(path), q)
    questions = load_questions(str(path))
    assert len(questions) == 2
    assert questions[1].text == "Another question?"
    assert "\n\n" not in path.read_text()

def test_save_question_with_newline(tmp_path):
    path = tmp_path / "q.csv"
    path.write_text(
        "question,a,b,c,d,answer\nWhat does list.append(x) return?,The updated list,A new list,None,The appended item,c\n"
    )

    q = Question("Another question?", ["w", "x", "y", "z"], "b")
    save_question(str(path), q)
    questions = load_questions(str(path))
    assert len(questions) == 2
    assert questions[1].text == "Another question?"
    assert "\n\n" not in path.read_text()


def test_save_results_new_file(tmp_path):
    path = tmp_path / "results.csv"
    save_results(str(path), [("Q1", True), ("Q2", False)])
    lines = path.read_text().splitlines()

    assert len(lines) == 3
    assert lines[0] == "timestamp,question,correct"
    assert lines[1].endswith(",Q1,True")
    assert lines[2].endswith(",Q2,False")


def test_save_results_existing_file(tmp_path):
    path = tmp_path / "results.csv"
    path.write_text("timestamp,question,correct\n2026-01-01T00:00:00,Old,True\n")

    save_results(str(path), [("New", False)])
    lines = path.read_text().splitlines()

    assert len(lines) == 3
    assert lines.count("timestamp,question,correct") == 1
    assert lines[-1].endswith(",New,False")


def test_count_misses(tmp_path):
    path = tmp_path / "results.csv"
    path.write_text(
        "timestamp,question,correct\n"
        "2026-01-01T00:00:00,Q1,False\n"
        "2026-01-01T00:00:00,Q2,True\n"
        "2026-01-02T00:00:00,Q1,False\n"
        "2026-01-02T00:00:00,Q3,False\n"
    )
    assert count_misses(str(path)) == {"Q1": 2, "Q3": 1}


def test_review_questions():
    misses = {"Q3": 2, "Q1": 1}
    result = review_questions(questions, misses, 5)
    assert [q.text for q in result] == ["Q3", "Q1"]
    result = review_questions(questions, misses, 1)
    assert [q.text for q in result] == ["Q3"]
