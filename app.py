# DSA Project: Student Record Management System
import streamlit as st

st.set_page_config(page_title="Student Record Management", layout="centered")
st.title("Student Record Management System")
st.caption("DSA project: lists, dictionaries, linear search and sorting.")

# Records live in the visitor's session (they reset when the page is reloaded)
if "students" not in st.session_state:
    st.session_state.students = []
students = st.session_state.students


def add_student(roll, name, marks_text):
    for student in students:
        if student["roll"] == roll:
            return "error", "Roll number already exists!"

    try:
        marks = float(marks_text)
        if not 0 <= marks <= 100:
            return "error", "Marks must be between 0 and 100."
    except ValueError:
        return "error", "Please enter valid marks."

    students.append({
        "roll": roll,
        "name": name,
        "marks": marks
    })
    return "success", "Student added successfully!"


def search_student(roll):
    for student in students:  # Linear search: O(n)
        if student["roll"] == roll:
            return student
    return None


def update_student(roll, marks_text):
    for student in students:
        if student["roll"] == roll:
            try:
                marks = float(marks_text)
                if not 0 <= marks <= 100:
                    return "error", "Marks must be between 0 and 100."
                student["marks"] = marks
                return "success", "Record updated successfully!"
            except ValueError:
                return "error", "Invalid marks."
    return "error", "Student not found."


def delete_student(roll):
    for i, student in enumerate(students):
        if student["roll"] == roll:
            students.pop(i)
            return "success", "Student deleted successfully!"
    return "error", "Student not found."


def sort_students():
    students.sort(
        key=lambda student: student["marks"],
        reverse=True
    )


def show(result):
    kind, msg = result
    (st.success if kind == "success" else st.error)(msg)


tabs = st.tabs(["Add", "Display", "Search", "Update", "Delete", "Sort by Marks"])

with tabs[0]:
    with st.form("add", clear_on_submit=True):
        roll = st.text_input("Roll number")
        name = st.text_input("Student name")
        marks = st.text_input("Marks (0-100)")
        if st.form_submit_button("Add Student"):
            show(add_student(roll, name, marks))

with tabs[1]:
    if not students:
        st.info("No student records found.")
    else:
        st.subheader("Student Records")
        st.dataframe(students, hide_index=True, width="stretch")

with tabs[2]:
    roll = st.text_input("Enter roll number to search", key="s_roll")
    if st.button("Search"):
        found = search_student(roll)
        if found:
            st.success("Student found:")
            st.json(found)
        else:
            st.error("Student not found.")

with tabs[3]:
    roll = st.text_input("Enter roll number to update", key="u_roll")
    marks = st.text_input("Enter new marks", key="u_marks")
    if st.button("Update"):
        show(update_student(roll, marks))

with tabs[4]:
    roll = st.text_input("Enter roll number to delete", key="d_roll")
    if st.button("Delete"):
        show(delete_student(roll))

with tabs[5]:
    if st.button("Sort students by marks (descending)"):
        sort_students()
        st.success("Students sorted by marks.")
        if students:
            st.dataframe(students, hide_index=True, width="stretch")
        else:
            st.info("No student records found.")
