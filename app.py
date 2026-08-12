from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
from datetime import date

import config
from db import get_db, run

app = Flask(__name__)
app.secret_key = "library-secret-key"


@app.context_processor
def inject_globals():
    return {"now_year": date.today().year}


# Supabase client
sb = get_db()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ==================== Read helpers ====================
def fetch_books():
    data, _ = run(sb.table("books").select("*").order("id"))
    return data if data else []


def fetch_book(book_id):
    data, _ = run(sb.table("books").select("*").eq("id", book_id).limit(1))
    return data[0] if data else None


def fetch_students():
    data, _ = run(sb.table("students").select("*").order("id"))
    return data if data else []


def fetch_student(student_id):
    data, _ = run(sb.table("students").select("*").eq("id", student_id).limit(1))
    return data[0] if data else None


def fetch_borrows():
    data, _ = run(sb.table("borrows").select("*").order("id"))
    return data if data else []


# ==================== Auth ====================
@app.route("/")
def home():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == config.ADMIN_USER and password == config.ADMIN_PASS:
            session["logged_in"] = True
            session["username"] = username
            flash("Welcome back! You have logged in successfully.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password. Please try again.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# ==================== Dashboard ====================
@app.route("/dashboard")
@login_required
def dashboard():
    books = fetch_books()
    borrows = fetch_borrows()

    total_books = sum(b["quantity"] for b in books)
    total_students = len(fetch_students())

    borrowed = [b for b in borrows if not b["returned"]]
    returned = [b for b in borrows if b["returned"]]

    recent_borrows = sorted(borrows, key=lambda b: b["id"], reverse=True)[:5]
    recent_returns = sorted(
        returned, key=lambda b: (b["return_date"] or ""), reverse=True
    )[:5]

    counts = {
        "total_books": total_books,
        "total_students": total_students,
        "borrowed": len(borrowed),
        "returned": len(returned),
    }
    return render_template(
        "dashboard.html",
        counts=counts,
        recent_borrows=recent_borrows,
        recent_returns=recent_returns,
    )


# ==================== Books ====================
@app.route("/books")
@login_required
def books_page():
    query = request.args.get("q", "").strip().lower()
    books = fetch_books()
    if query:
        books = [
            b for b in books
            if query in b["title"].lower()
            or query in b["author"].lower()
            or query in b["category"].lower()
            or str(b["id"]) == query
        ]
    return render_template("books.html", books=books, query=request.args.get("q", ""))


@app.route("/books/add", methods=["GET", "POST"])
@login_required
def add_book():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        try:
            quantity = int(request.form.get("quantity", 0))
        except ValueError:
            quantity = 0

        if not (title and author and category) or quantity <= 0:
            flash("Please fill in all book details with a valid quantity.", "error")
            return redirect(url_for("add_book"))

        data, err = run(sb.table("books").insert({
            "title": title,
            "author": author,
            "category": category,
            "quantity": quantity,
            "available": quantity,
        }))
        if err:
            flash(f"Could not add the book. Supabase error: {err}", "error")
            return redirect(url_for("add_book"))

        flash("Book added successfully.", "success")
        return redirect(url_for("books_page"))

    return render_template("book_form.html", book=None, title="Add Book")


@app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    book = fetch_book(book_id)
    if not book:
        flash("Book not found.", "error")
        return redirect(url_for("books_page"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        try:
            quantity = int(request.form.get("quantity", 0))
        except ValueError:
            quantity = 0

        if not (title and author and category) or quantity <= 0:
            flash("Please fill in all book details with a valid quantity.", "error")
            return redirect(url_for("edit_book", book_id=book_id))

        difference = quantity - book["quantity"]
        new_available = max(0, book["available"] + difference)

        data, err = run(
            sb.table("books").update({
                "title": title,
                "author": author,
                "category": category,
                "quantity": quantity,
                "available": new_available,
            }).eq("id", book_id)
        )
        if err:
            flash(f"Could not update the book. Supabase error: {err}", "error")
            return redirect(url_for("edit_book", book_id=book_id))

        flash("Book updated successfully.", "success")
        return redirect(url_for("books_page"))

    return render_template("book_form.html", book=book, title="Edit Book")


@app.route("/books/<int:book_id>/delete", methods=["POST"])
@login_required
def delete_book(book_id):
    data, err = run(sb.table("books").delete().eq("id", book_id))
    if err:
        flash(f"Could not delete the book. Supabase error: {err}", "error")
        return redirect(url_for("books_page"))
    flash("Book deleted successfully.", "success")
    return redirect(url_for("books_page"))


# ==================== Students ====================
@app.route("/students")
@login_required
def students_page():
    query = request.args.get("q", "").strip().lower()
    students = fetch_students()
    if query:
        students = [
            s for s in students
            if query in s["name"].lower()
            or query in s["email"].lower()
            or query in (s["phone"] or "").lower()
            or str(s["id"]) == query
        ]
    return render_template("students.html", students=students, query=request.args.get("q", ""))


@app.route("/students/add", methods=["GET", "POST"])
@login_required
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()

        if not name:
            flash("Student name is required.", "error")
            return redirect(url_for("add_student"))

        data, err = run(sb.table("students").insert({
            "name": name,
            "phone": phone,
            "email": email,
        }))
        if err:
            flash(f"Could not add the student. Supabase error: {err}", "error")
            return redirect(url_for("add_student"))

        flash("Student added successfully.", "success")
        return redirect(url_for("students_page"))

    return render_template("student_form.html", student=None, title="Add Student")


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    student = fetch_student(student_id)
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("students_page"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()

        if not name:
            flash("Student name is required.", "error")
            return redirect(url_for("edit_student", student_id=student_id))

        data, err = run(
            sb.table("students").update({
                "name": name,
                "phone": phone,
                "email": email,
            }).eq("id", student_id)
        )
        if err:
            flash(f"Could not update the student. Supabase error: {err}", "error")
            return redirect(url_for("edit_student", student_id=student_id))

        flash("Student updated successfully.", "success")
        return redirect(url_for("students_page"))

    return render_template("student_form.html", student=student, title="Edit Student")


@app.route("/students/<int:student_id>/delete", methods=["POST"])
@login_required
def delete_student(student_id):
    data, err = run(sb.table("students").delete().eq("id", student_id))
    if err:
        flash(f"Could not delete the student. Supabase error: {err}", "error")
        return redirect(url_for("students_page"))
    flash("Student deleted successfully.", "success")
    return redirect(url_for("students_page"))


# ==================== Borrow ====================
@app.route("/borrow", methods=["GET", "POST"])
@login_required
def borrow_book():
    if request.method == "POST":
        try:
            student_id = int(request.form.get("student_id"))
            book_id = int(request.form.get("book_id"))
        except (TypeError, ValueError):
            flash("Please select a student and a book.", "error")
            return redirect(url_for("borrow_book"))

        borrow_date = request.form.get("borrow_date", "").strip()
        due_date = request.form.get("due_date", "").strip()

        student = fetch_student(student_id)
        book = fetch_book(book_id)

        if not student or not book:
            flash("Please select a valid student and book.", "error")
            return redirect(url_for("borrow_book"))
        if book["available"] <= 0:
            flash(f"No copies of '{book['title']}' are currently available.", "error")
            return redirect(url_for("borrow_book"))
        if not borrow_date or not due_date:
            flash("Borrow date and due date are required.", "error")
            return redirect(url_for("borrow_book"))

        # Create borrow record
        data, err = run(sb.table("borrows").insert({
            "student_id": student_id,
            "student_name": student["name"],
            "book_id": book_id,
            "book_title": book["title"],
            "borrow_date": borrow_date,
            "due_date": due_date,
            "returned": False,
            "return_date": None,
        }))
        if err:
            flash(f"Could not register the borrowing. Supabase error: {err}", "error")
            return redirect(url_for("borrow_book"))

        # Decrement the book's available copies
        run(
            sb.table("books")
            .update({"available": book["available"] - 1})
            .eq("id", book_id)
        )

        flash("Book borrowed successfully.", "success")
        return redirect(url_for("dashboard"))

    books = fetch_books()
    available_books = [b for b in books if b["available"] > 0]
    active_borrows = [b for b in fetch_borrows() if not b["returned"]]
    return render_template(
        "borrow.html",
        students=fetch_students(),
        books=available_books,
        active_borrows=active_borrows,
        today_date=date.today().isoformat(),
    )


# ==================== Returned Books ====================
@app.route("/returned")
@login_required
def returned_books():
    return_records = [b for b in fetch_borrows() if b["returned"]]
    return render_template("returned.html", returns=return_records)


@app.route("/borrows/<int:borrow_id>/return", methods=["POST"])
@login_required
def return_book(borrow_id):
    data, _ = run(sb.table("borrows").select("*").eq("id", borrow_id).limit(1))
    rec = data[0] if data else None

    if rec and not rec["returned"]:
        data, err = run(
            sb.table("borrows").update({
                "returned": True,
                "return_date": date.today().isoformat(),
            }).eq("id", borrow_id)
        )
        if err:
            flash(f"Could not mark the book as returned. Supabase error: {err}", "error")
            return redirect(request.referrer or url_for("dashboard"))

        book = fetch_book(rec["book_id"])
        if book:
            new_available = min(book["quantity"], book["available"] + 1)
            run(
                sb.table("books").update({"available": new_available}).eq("id", rec["book_id"])
            )

        flash("Book returned successfully.", "success")
    else:
        flash("Borrowing record not found or already returned.", "error")
    return redirect(request.referrer or url_for("dashboard"))


if __name__ == "__main__":
    host = config.SUPABASE_URL.split("//")[1].split(".")[0]
    print(f"[LibraFlow] Starting. Supabase project: {host} (host from SUPABASE_URL)")
    # load_dotenv=False -> do NOT let a stray .env (e.g. in a parent folder)
    # override config.py and point the app at the wrong Supabase project.
    app.run(debug=True, load_dotenv=False)
