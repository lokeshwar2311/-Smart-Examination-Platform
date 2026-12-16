from admin import show_admin_dashboard
from faculty import show_faculty_dashboard
from student import show_student_dashboard
import streamlit as st
from auth import register_user, login_user

st.set_page_config(
    page_title="Smart Examination Platform",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 Smart Examination Platform")
st.write("Online Assessment and Academic Evaluation System")

# Session state
if "user" not in st.session_state:
    st.session_state.user = None

# Logout function
def logout():
    st.session_state.user = None
    st.rerun()


# Dashboard
if st.session_state.user:

    user = st.session_state.user

    st.success(f"Welcome, {user['name']}!")

    st.subheader("Your Dashboard")

    st.write("Name:", user["name"])
    st.write("Email:", user["email"])
    st.write("Role:", user["role"])


    if user["role"] == "Admin":
        show_admin_dashboard(user)

    elif user["role"] == "Faculty":
        show_faculty_dashboard(user)

    elif user["role"] == "Student":
        show_student_dashboard(user)

    st.button("Logout", on_click=logout)




# Login and Registration
else:

    option = st.radio(
        "Select an option",
        ["Login", "Register"],
        horizontal=True
    )

    if option == "Login":

        st.subheader("User Login")

        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            if not email or not password:
                st.warning("Please enter all fields.")

            else:
                user = login_user(email, password)

                if user:
                    st.session_state.user = user
                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error("Invalid email or password.")


    else:

        st.subheader("Create Account")

        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input(
            "Create Password",
            type="password"
        )

        role = st.selectbox(
            "Select Role",
            ["Student", "Faculty"]
        )

        if st.button("Register"):

            success, message = register_user(
                name,
                email,
                password,
                role
            )

            if success:
                st.success(message)
            else:
                st.error(message)
