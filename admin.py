
import streamlit as st
from datetime import datetime

from database import fetch_all, execute_query


def show_admin_dashboard(user):

    st.title("🛡️ Admin Dashboard")
    st.write(f"Welcome, {user['name']}!")

    st.divider()

    # Dashboard statistics
    users = fetch_all("SELECT * FROM users")
    exams = fetch_all("SELECT * FROM exams")

    students = fetch_all(
        "SELECT id FROM users WHERE role = 'Student'"
    )

    faculty = fetch_all(
        "SELECT id, name, email FROM users WHERE role = 'Faculty'"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Users", len(users))
    col2.metric("Students", len(students))
    col3.metric("Total Exams", len(exams))

    st.divider()

    # Create examination
    st.subheader("➕ Create Examination")

    if not faculty:
        st.warning(
            "Register at least one Faculty account before creating an exam."
        )

    else:
        with st.form("create_exam_form"):

            title = st.text_input("Examination Title")
            subject = st.text_input("Subject")

            duration = st.number_input(
                "Duration (minutes)",
                min_value=1,
                max_value=300,
                value=60
            )

            assigned_faculty = st.selectbox(
                "Assign Faculty",
                faculty,
                format_func=lambda f: f["name"] + " (" + f["email"] + ")"
            )

            start_date = st.date_input("Start Date")
            start_time = st.time_input("Start Time")

            end_date = st.date_input("End Date")
            end_time = st.time_input("End Time")

            submitted = st.form_submit_button("Create Exam")

            if submitted:

                start_datetime = datetime.combine(
                    start_date, start_time
                )

                end_datetime = datetime.combine(
                    end_date, end_time
                )

                if not title.strip() or not subject.strip():
                    st.error("Please enter the title and subject.")

                elif end_datetime <= start_datetime:
                    st.error("End time must be after start time.")

                else:
                    execute_query(
                        """
                        INSERT INTO exams
                        (title, subject, duration, total_marks,
                         start_time, end_time, created_by, status)
                        VALUES (%s, %s, %s, 0, %s, %s, %s, 'Draft')
                        """,
                        (
                            title.strip(),
                            subject.strip(),
                            duration,
                            start_datetime,
                            end_datetime,
                            assigned_faculty["id"]
                        )
                    )

                    st.success("Examination created successfully!")
                    st.rerun()

    st.divider()

    # Display registered users
    st.subheader("👥 Registered Users")

    if users:
        for person in users:
            st.write(
                f"**{person['name']}** | "
                f"{person['email']} | "
                f"{person['role']}"
            )
    else:
        st.info("No users registered.")

    st.divider()

    # Display examinations
    st.subheader("📝 All Examinations")

    if exams:

        for exam in exams:

            with st.expander(
                f"{exam['title']} - {exam['subject']}"
            ):

                st.write("Exam ID:", exam["id"])
                st.write("Duration:", exam["duration"], "minutes")
                st.write("Total Marks:", exam["total_marks"])
                st.write("Start:", exam["start_time"])
                st.write("End:", exam["end_time"])
                st.write("Current Status:", exam["status"])

                new_status = st.selectbox(
                    "Change Status",
                    ["Draft", "Published", "Closed"],
                    index=["Draft", "Published", "Closed"].index(
                        exam["status"]
                    ),
                    key=f"status_{exam['id']}"
                )

                if st.button(
                    "Update Status",
                    key=f"update_{exam['id']}"
                ):

                    execute_query(
                        "UPDATE exams SET status = %s WHERE id = %s",
                        (new_status, exam["id"])
                    )

                    st.success("Exam status updated!")
                    st.rerun()

    else:
        st.info("No examinations created yet.")





    # ADMIN RESULTS AND ANALYTICS
    st.divider()
    st.header("📊 Results & Analytics")

    # Dashboard Statistics
    student_count = fetch_all(
        "SELECT COUNT(*) AS total FROM users WHERE role = 'Student'"
    )

    exam_count = fetch_all(
        "SELECT COUNT(*) AS total FROM exams"
    )

    attempt_count = fetch_all(
        "SELECT COUNT(*) AS total FROM attempts WHERE status = 'Submitted'"
    )

    average_score = fetch_all(
        """
        SELECT ROUND(AVG(score), 2) AS average
        FROM attempts
        WHERE status = 'Submitted'
        """
    )

    total_students = student_count[0]["total"]
    total_exams = exam_count[0]["total"]
    total_attempts = attempt_count[0]["total"]
    avg_score = average_score[0]["average"] or 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Total Exams", total_exams)
    col3.metric("Submitted Exams", total_attempts)
    col4.metric("Average Score", avg_score)

    # All Student Results
    st.subheader("📋 All Student Results")

    results = fetch_all(
        """
        SELECT
            u.name AS Student,
            e.title AS Examination,
            a.score AS Marks_Obtained,
            e.total_marks AS Total_Marks,
            a.status AS Status,
            a.submit_time AS Submission_Time
        FROM attempts a
        JOIN users u ON a.user_id = u.id
        JOIN exams e ON a.exam_id = e.id
        ORDER BY a.submit_time DESC
        """
    )

    if results:
        st.dataframe(results, use_container_width=True)
    else:
        st.info("No examination results available yet.")

    # Top Performing Students
    st.subheader("🏆 Top Performing Students")

    top_students = fetch_all(
        """
        SELECT
            u.name AS Student,
            COUNT(a.id) AS Exams_Attended,
            ROUND(AVG(
                100.0 * a.score / NULLIF(e.total_marks, 0)
            ), 2) AS Average_Percentage
        FROM attempts a
        JOIN users u ON a.user_id = u.id
        JOIN exams e ON a.exam_id = e.id
        WHERE a.status = 'Submitted'
        GROUP BY u.id, u.name
        ORDER BY Average_Percentage DESC
        LIMIT 5
        """
    )

    if top_students:
        st.dataframe(top_students, use_container_width=True)
    else:
        st.info("No student performance data available yet.")
