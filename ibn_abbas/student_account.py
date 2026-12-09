# student_account.py
# Student registration, login and profile functions.

from werkzeug.security import generate_password_hash, check_password_hash  # comes with Flask

from data_files import read_table, add_record, run_change


def find_student(student_id):
    """Return the student's record, or None if not registered."""
    for student in read_table("students"):
        if student["student_id"] == student_id:
            return student
    return None


def register_student(form):
    """Check the registration form and save the new student.
    Returns an error message, or "" if registration worked."""
    student_id = form.get("student_id", "").strip()
    name = form.get("name", "").strip()
    email = form.get("email", "").strip()
    department = form.get("department", "").strip()
    phone = form.get("phone", "").strip()
    password = form.get("password", "")
    confirm = form.get("confirm_password", "")

    # Check every field
    if not (student_id and name and email and department and phone and password):
        return "Please fill in all fields."
    if "@" not in email:
        return "Please enter a valid email."
    if len(password) < 6:
        return "Password must be at least 6 characters."
    if password != confirm:
        return "Passwords do not match."
    if find_student(student_id):
        return "This Student ID is already registered."

    # Never save the plain password, only its hash
    add_record("students", {
        "student_id": student_id,
        "name": name,
        "email": email,
        "department": department,
        "phone": phone,
        "password_hash": generate_password_hash(password),
    })
    return ""


def check_login(student_id, password):
    """Return True if the Student ID and password are correct."""
    student = find_student(student_id.strip())
    return student is not None and check_password_hash(student["password_hash"], password)


def update_profile(student_id, form):
    """Update name, email, department and phone. Returns an error message or ""."""
    name = form.get("name", "").strip()
    email = form.get("email", "").strip()
    department = form.get("department", "").strip()
    phone = form.get("phone", "").strip()

    if not (name and email and department and phone):
        return "Please fill in all fields."
    if "@" not in email:
        return "Please enter a valid email."

    run_change(
        "UPDATE students SET name = ?, email = ?, department = ?, phone = ? WHERE student_id = ?",
        (name, email, department, phone, student_id),
    )
    return ""
