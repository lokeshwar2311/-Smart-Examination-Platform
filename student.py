
import streamlit as st
from datetime import datetime, timedelta

from streamlit_autorefresh import st_autorefresh
from database import fetch_all, execute_query


def submit_exam(attempt_id, questions, exam_id):
    score = 0

    for q in questions:
        selected = st.session_state.get(
            f"answer_{attempt_id}_{q['id']}"
        )

        is_correct = selected == q["correct_answer"]
        marks = q["marks"] if is_correct else 0
        score += marks

        execute_query(
            """
            INSERT INTO answers
            (attempt_id, question_id, selected_answer,
            is_correct, marks_obtained)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (attempt_id, question_id)
            DO UPDATE SET
            selected_answer = EXCLUDED.selected_answer,
            is_correct = EXCLUDED.is_correct,
            marks_obtained = EXCLUDED.marks_obtained;
            """,
            (
                attempt_id,
                q["id"],
                selected,
                is_correct,
                marks
            )
        )

    execute_query(
        """
        UPDATE attempts
        SET score = %s,
            submit_time = NOW(),
            status = 'Submitted'
        WHERE id = %s
        """,
        (score, attempt_id)
    )



def show_student_dashboard(user):

    st.title("🎓 Student Dashboard")
    st.write(f"Welcome, {user['name']}!")

    st.divider()

    # Find available examinations
    exams = fetch_all(
        """
        SELECT * FROM exams
        WHERE status = 'Published'
          AND start_time <= NOW()
          AND end_time >= NOW()
        ORDER BY start_time
        """
    )

    st.subheader("📝 Available Examinations")

    if not exams:
        st.info("There are no available examinations right now.")
        return

    for exam in exams:

        st.markdown(f"### {exam['title']}")
        st.write("Subject:", exam["subject"])
        st.write("Duration:", exam["duration"], "minutes")
        st.write("Total Marks:", exam["total_marks"])

        # Check previous attempt
        previous = fetch_all(
            """
            SELECT * FROM attempts
            WHERE exam_id = %s AND user_id = %s
            ORDER BY id DESC
            LIMIT 1
            """,
            (exam["id"], user["id"])
        )

        if previous and previous[0]["status"] == "Submitted":
            st.success(
                f"You have completed this exam. "
                f"Your score: {previous[0]['score']}/"
                f"{exam['total_marks']}"
            )
            continue

        if previous:
            attempt = previous[0]

        else:
            if st.button(
                f"Start Exam: {exam['title']}",
                key=f"start_{exam['id']}"
            ):
                attempt_id = execute_query(
                    """
                    INSERT INTO attempts (exam_id, user_id)
                    VALUES (%s, %s)
                    """,
                    (exam["id"], user["id"])
                )

                st.session_state[
                    f"active_attempt_{exam['id']}"
                ] = attempt_id

                st.rerun()

            continue

        # Load active attempt
        attempt_id = attempt["id"]

        questions = fetch_all(
            """
            SELECT id, question, option_a, option_b,
                   option_c, option_d, correct_answer, marks
            FROM questions
            WHERE exam_id = %s
            ORDER BY id
            """,
            (exam["id"],)
        )

        st.write("DEBUG - Exam ID:", exam["id"])
        st.write("DEBUG - Questions found:", len(questions))

        if not questions:
            st.warning("This examination has no questions yet.")
            continue

        # Calculate remaining time
        deadline = attempt["start_time"] + timedelta(
            minutes=exam["duration"]
        )

        remaining = int(
            (deadline - datetime.now()).total_seconds()
        )

        if remaining <= 0:
            st.warning("Time is over. Submitting your exam.")

            submit_exam(attempt_id, questions, exam["id"])
            st.rerun()

        else:
            st_autorefresh(
                interval=1000,
                key=f"timer_{attempt_id}"
            )

            minutes, seconds = divmod(remaining, 60)

            st.subheader("⏱️ Examination Timer")
            st.metric(
                "Time Remaining",
                f"{minutes:02d}:{seconds:02d}"
            )

            st.divider()

            st.subheader("Answer the Questions")

            for index, q in enumerate(questions, 1):

                st.markdown(
                    f"**Question {index}: {q['question']}**"
                )

                options = {
                    "A": q["option_a"],
                    "B": q["option_b"],
                    "C": q["option_c"],
                    "D": q["option_d"]
                }

                st.radio(
                    "Select your answer",
                    options=list(options.keys()),
                    format_func=lambda x: f"{x}. {options[x]}",
                    key=f"answer_{attempt_id}_{q['id']}",
                    index=None
                )

                st.caption(f"Marks: {q['marks']}")
                st.divider()

            if st.button(
                "Submit Examination",
                key=f"submit_{attempt_id}",
                type="primary"
            ):
                submit_exam(
                    attempt_id,
                    questions,
                    exam["id"]
                )

                st.success("Examination submitted successfully!")
                st.rerun()
