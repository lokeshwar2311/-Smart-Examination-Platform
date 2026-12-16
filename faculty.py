
import streamlit as st
from database import fetch_all, execute_query


def show_faculty_dashboard(user):

    st.title("👨‍🏫 Faculty Dashboard")
    st.write(f"Welcome, {user['name']}!")

    st.divider()

    # Fetch exams assigned to this faculty member
    exams = fetch_all(
        """
        SELECT * FROM exams
        WHERE created_by = %s
        ORDER BY id DESC
        """,
        (user["id"],)
    )

    st.subheader("📚 My Examinations")

    if not exams:
        st.info("No examinations assigned to you yet.")
        return

    for exam in exams:

        with st.expander(
            f"{exam['title']} - {exam['subject']}"
        ):

            st.write("Duration:", exam["duration"], "minutes")
            st.write("Status:", exam["status"])
            st.write("Total Marks:", exam["total_marks"])

            # Add questions
            st.subheader("➕ Add MCQ Question")

            with st.form(f"question_form_{exam['id']}"):

                question = st.text_area("Enter Question")

                option_a = st.text_input("Option A")
                option_b = st.text_input("Option B")
                option_c = st.text_input("Option C")
                option_d = st.text_input("Option D")

                correct_answer = st.selectbox(
                    "Correct Answer",
                    ["A", "B", "C", "D"]
                )

                marks = st.number_input(
                    "Marks",
                    min_value=1,
                    max_value=100,
                    value=1
                )

                submitted = st.form_submit_button(
                    "Save Question"
                )

                if submitted:

                    if not all([
                        question.strip(),
                        option_a.strip(),
                        option_b.strip(),
                        option_c.strip(),
                        option_d.strip()
                    ]):
                        st.error("Please fill in all question fields.")

                    else:

                        execute_query(
                            """
                            INSERT INTO questions
                            (exam_id, question, option_a, option_b,
                             option_c, option_d, correct_answer, marks)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                            """,
                            (
                                exam["id"],
                                question.strip(),
                                option_a.strip(),
                                option_b.strip(),
                                option_c.strip(),
                                option_d.strip(),
                                correct_answer,
                                marks
                            )
                        )

                        # Update total examination marks
                        execute_query(
                            """
                            UPDATE exams
                            SET total_marks = (
                                SELECT COALESCE(SUM(marks), 0)
                                FROM questions
                                WHERE exam_id = %s
                            )
                            WHERE id = %s
                            """,
                            (exam["id"], exam["id"])
                        )

                        st.success("Question added successfully!")
                        st.rerun()

            # Display existing questions
            st.subheader("📝 Existing Questions")

            questions = fetch_all(
                """
                SELECT * FROM questions
                WHERE exam_id = %s
                ORDER BY id
                """,
                (exam["id"],)
            )

            if questions:
                for index, q in enumerate(questions, 1):

                    st.write(
                        f"**Q{index}. {q['question']}**"
                    )

                    st.write("A.", q["option_a"])
                    st.write("B.", q["option_b"])
                    st.write("C.", q["option_c"])
                    st.write("D.", q["option_d"])

                    st.caption(
                        f"Correct answer: {q['correct_answer']} | "
                        f"Marks: {q['marks']}"
                    )

                    st.divider()

            else:
                st.info("No questions added yet.")





    # Student Examination Results
    st.divider()
    st.subheader("📊 Student Examination Results")

    results = fetch_all(
        """
        SELECT
            u.name AS Student_Name,
            e.title AS Exam_Title,
            a.score AS Marks_Obtained,
            e.total_marks AS Total_Marks,
            a.status AS Status,
            a.submit_time AS Submission_Time
        FROM attempts a
        JOIN users u ON a.user_id = u.id
        JOIN exams e ON a.exam_id = e.id
        WHERE e.created_by = %s
          AND a.status = 'Submitted'
        ORDER BY a.submit_time DESC
        """,
        (user["id"],)
    )

    if results:
        st.dataframe(results, use_container_width=True)
    else:
        st.info("No student results available yet.")
