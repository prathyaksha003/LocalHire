
import os
import hmac
import hashlib
import secrets
from datetime import datetime, timedelta

import sqlite3

import smtplib
from email.message import EmailMessage
from email.utils import formataddr

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from worker_assignment import get_available_workers
app = Flask(__name__)
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "localhire-demo-secret-change-before-deployment"
)

# Demo secret. Configure a private OTP_SECRET before deployment.
OTP_SECRET = os.environ.get(
    "OTP_SECRET",
    "localhire-demo-only-change-this"
).encode()


# Connect to MySQL
DB_PATH = os.path.join(os.path.dirname(__file__), "localhire.db")

def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def send_booking_otp_email(customer_email, otp, booking_id):
    sender_email = os.environ["LOCALHIRE_EMAIL"]
    app_password = os.environ["LOCALHIRE_EMAIL_APP_PASSWORD"]

    message = EmailMessage()
    message["From"] = formataddr(("LocalHire", sender_email))
    message["To"] = customer_email
    message["Subject"] = f"LocalHire Booking Verification - #{booking_id}"

    message.set_content(f"""
Hello,

Your LocalHire booking verification OTP is:

{otp}

Booking ID: {booking_id}

This OTP is valid for 5 minutes.

Regards,
LocalHire Team
""")

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(message)


def send_completion_otp_email(customer_email, otp, booking_id):

    sender_email = os.environ["LOCALHIRE_EMAIL"]
    app_password = os.environ["LOCALHIRE_EMAIL_APP_PASSWORD"]

    message = EmailMessage()
    message["From"] = formataddr(("LocalHire", sender_email))
    message["To"] = customer_email
    message["Subject"] = f"LocalHire Service Completion Verification - #{booking_id}"

    message.set_content(f"""
Hello,

Your LocalHire service completion verification OTP is:

{otp}

Booking ID: {booking_id}

This OTP is valid for 5 minutes.

Regards,
LocalHire Team
""")

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(message)

def send_status_notification(customer_email, booking_id, status):

    sender_email = os.environ.get("LOCALHIRE_EMAIL")
    app_password = os.environ.get("LOCALHIRE_EMAIL_APP_PASSWORD")

    if not sender_email or not app_password:
        app.logger.warning("Email settings unavailable.")
        return

    admin_email = os.environ.get("LOCALHIRE_ADMIN_EMAIL")

    recipients = []
    if customer_email:
        recipients.append(customer_email)
    if admin_email:
        recipients.append(admin_email)

    for recipient in recipients:
        try:
            message = EmailMessage()
            message["From"] = formataddr(("LocalHire", sender_email))
            message["To"] = recipient
            message["Subject"] = f"LocalHire Booking Update - #{booking_id}"

            message.set_content(
                f"Hello,\n\n"
                f"Your booking #{booking_id} status is now: {status}.\n\n"
                f"Regards,\nLocalHire Team"
            )

            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(sender_email, app_password)
                server.send_message(message)

        except Exception:
            app.logger.exception(
                "Status notification failed for booking %s", booking_id
            )

def init_db():
    connection = get_db_connection()

    # Create bookings table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            service TEXT NOT NULL,
            booking_date TEXT NOT NULL,
            pricing_type TEXT,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            days INTEGER DEFAULT 1,
            address TEXT,
            starting_price REAL,
            booking_status TEXT DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            booking_otp_hash TEXT,
            booking_otp_expires_at TEXT,
            booking_verified INTEGER NOT NULL DEFAULT 0,
            completion_otp_hash TEXT,
            completion_otp_expires_at TEXT,
            payment_status TEXT DEFAULT 'Pending',
            payment_amount REAL DEFAULT 0,
            payment_method TEXT,
            payment_date TEXT
        )
    """)

    # Check existing booking columns
    existing_columns = {
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(bookings)"
        ).fetchall()
    }

    # Safely add missing payment columns
    
    new_columns = {
    "payment_status": "TEXT DEFAULT 'Pending'",
    "payment_amount": "REAL DEFAULT 0",
    "payment_method": "TEXT",
    "payment_date": "TEXT",
    "email": "TEXT",
    "assigned_worker_id": "INTEGER",
   "status_updated_at"  : "TEXT"
}


    for column, definition in new_columns.items():
        if column not in existing_columns:
            connection.execute(
                f"ALTER TABLE bookings ADD COLUMN {column} {definition}"
            )

    # Create users table separately
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('customer', 'worker')),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
        # Create separate administrators table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS worker_applications (
            application_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            category TEXT NOT NULL,
            experience TEXT NOT NULL,
            application_status TEXT DEFAULT 'Pending',
            applied_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


init_db()


# Generate a secure six-digit OTP
def generate_otp():
    return f"{secrets.randbelow(1000000):06d}"


# Hash OTP before storing it
def hash_otp(booking_id, otp):
    message = f"{booking_id}:{otp}".encode()
    return hmac.new(
        OTP_SECRET,
        message,
        hashlib.sha256
    ).hexdigest()


@app.route("/")
def home():
    return render_template("welcome.html")
@app.route("/customer-home")
def customer_home():

    if "user_id" not in session or session.get("user_role") != "customer":
        return redirect(url_for("customer_login"))

    return render_template("index.html")
@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out successfully.", "success")
    return redirect(url_for("home"))


@app.route("/worker")
def worker_dashboard():

    if "user_id" not in session or session.get("user_role") != "worker":
        return redirect(url_for("worker_login"))

    connection = get_db_connection()

    try:
        worker = connection.execute(
            """
            SELECT user_id, full_name, email
            FROM users
            WHERE user_id = ? AND role = 'worker'
            """,
            (session["user_id"],)
        ).fetchone()

        if not worker:
            return redirect(url_for("worker_login"))

        categories = connection.execute(
            """
            SELECT category_key
            FROM worker_services
            WHERE worker_id = ?
            """,
            (session["user_id"],)
        ).fetchall()

        worker_categories = [
            row["category_key"].replace("_", " ").title()
            for row in categories
        ]

        return render_template(
            "worker.html",
            worker_name=worker["full_name"],
            worker_email=worker["email"],
            worker_id=worker["user_id"],
            worker_categories=worker_categories
        )

    finally:
        connection.close()

# LOGIN PAGE ROUTES
# --------------------------------

@app.route("/customer-login", methods=["GET", "POST"])
def customer_login():

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        try:
            user = connection.execute(
                "SELECT * FROM users WHERE email = ? AND role = 'customer'",
                (email,)
            ).fetchone()

            if user and check_password_hash(user["password_hash"], password):
                session["user_id"] = user["user_id"]
                session["user_role"] = user["role"]
                session["user_name"] = user["full_name"]

                return redirect(url_for("customer_home"))

            flash("Invalid email address or password.", "error")

        finally:
            connection.close()

    return render_template("customer_login.html")
@app.route("/customer-register", methods=["GET", "POST"])
def customer_register():

    if request.method == "POST":
        print("CUSTOMER REGISTRATION FORM SUBMITTED")
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([full_name, email, phone, password, confirm_password]):
            flash("Please fill in all fields.", "error")
            return render_template("customer_register.html")

        if not phone.isdigit() or len(phone) != 10:
            flash("Enter a valid 10-digit mobile number.", "error")
            return render_template("customer_register.html")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("customer_register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("customer_register.html")

        connection = get_db_connection()

        try:
            existing_user = connection.execute(
                "SELECT user_id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:
                flash("This email is already registered.", "error")
                return render_template("customer_register.html")

            connection.execute(
                """
                INSERT INTO users
                (full_name, email, phone, password_hash, role)
                VALUES (?, ?, ?, ?, 'customer')
                """,
                (
                    full_name,
                    email,
                    phone,
                    generate_password_hash(password)
                )
            )

            connection.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("customer_login"))

        finally:
            connection.close()

    return render_template("customer_register.html")


@app.route("/worker-login", methods=["GET", "POST"])
def worker_login():

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        try:
            worker = connection.execute(
                """
                SELECT * FROM users
                WHERE LOWER(full_name) = LOWER(?)
                AND email = ?
                AND role = 'worker'
                """,
                (full_name, email)
            ).fetchone()

            if worker and check_password_hash(
                worker["password_hash"], password
            ):
                session["user_id"] = worker["user_id"]
                session["user_role"] = worker["role"]
                session["user_name"] = worker["full_name"]

                return redirect("/worker")

            flash(
                "Invalid worker name, email or password.",
                "error"
            )

        finally:
            connection.close()

    return render_template("worker_login.html")

@app.route("/add-worker", methods=["GET", "POST"])
def add_worker():

    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not all([full_name, email, phone, password]):
            flash("Please fill in all fields.", "error")
            return render_template("add_worker.html")

        if not phone.isdigit() or len(phone) != 10:
            flash("Enter a valid 10-digit mobile number.", "error")
            return render_template("add_worker.html")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("add_worker.html")

        connection = get_db_connection()

        try:
            existing_user = connection.execute(
                "SELECT user_id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:
                flash("This email is already registered.", "error")
                return render_template("add_worker.html")

            connection.execute(
                """
                INSERT INTO users
                (full_name, email, phone, password_hash, role)
                VALUES (?, ?, ?, ?, 'worker')
                """,
                (
                    full_name,
                    email,
                    phone,
                    generate_password_hash(password)
                )
            )

            connection.commit()

            flash("Worker account created successfully!", "success")
            return redirect(url_for("admin_dashboard"))

        finally:
            connection.close()

    return render_template("add_worker.html")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        try:
            admin = connection.execute(
                "SELECT * FROM admins WHERE email = ?",
                (email,)
            ).fetchone()

            print("ADMIN EMAIL FOUND:", admin is not None)

            password_match = (
                check_password_hash(admin["password_hash"], password)
                if admin else False
            )

            print("ADMIN PASSWORD MATCH:", password_match)

            if admin and password_match:
                session["user_id"] = admin["admin_id"]
                session["user_role"] = "admin"
                session["user_name"] = admin["full_name"]

                return redirect(url_for("admin_dashboard"))

            flash("Invalid admin email or password.", "error")

        finally:
            connection.close()

    return render_template("admin_login.html")
# --------------------------------
# 1. CUSTOMER BOOKING
# --------------------------------



@app.route("/book", methods=["POST"])
def book_service():

    booking = request.get_json()

    if not booking:
        return jsonify({
            "success": False,
            "message": "No booking details received."
        }), 400

    required_fields = [
        "service",
        "customer_name",
        "phone",
        "email",
        "booking_date",
        "start_time",
        "end_time"
    ]

    for field in required_fields:
        if not booking.get(field):
            return jsonify({
                "success": False,
                "message": f"Please provide {field}."
            }), 400

    customer_email = booking.get("email", "").strip().lower()

    if "@" not in customer_email or "." not in customer_email.split("@")[-1]:
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
            INSERT INTO bookings
            (customer_name, phone, email, service, booking_date,
             pricing_type, start_time, end_time, days,
             address, starting_price, payment_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        values = (
            booking.get("customer_name"),
            booking.get("phone"),
            customer_email,
            booking.get("service"),
            booking.get("booking_date"),
            booking.get("pricing_type") or None,
            booking.get("start_time"),
            booking.get("end_time"),
            booking.get("days") or 1,
            booking.get("address") or None,
            booking.get("price") or booking.get("starting_price") or None,
            booking.get("price") or booking.get("starting_price") or 0
        )

        cursor.execute(sql, values)
        booking_id = cursor.lastrowid

        otp = generate_otp()
        otp_hash = hash_otp(booking_id, otp)
        expiry = (datetime.now() + timedelta(minutes=5)).isoformat()

        cursor.execute("""
            UPDATE bookings
            SET booking_otp_hash = ?,
                booking_otp_expires_at = ?,
                booking_verified = 0
            WHERE booking_id = ?
        """, (otp_hash, expiry, booking_id))

        connection.commit()

        
        # Send booking OTP to customer's email
        send_booking_otp_email(customer_email, otp, booking_id)

        return jsonify({
            "success": True,
            "message": "Booking received. Email verification will follow.",
            "booking_id": booking_id,
            "otp_required": True
        })

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception("Booking failed")

        return jsonify({
            "success": False,
            "message": "Unable to save your booking. Please try again."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
            # --------------------------------
# RESEND BOOKING OTP
# --------------------------------

@app.route("/resend-booking-otp", methods=["POST"])
def resend_booking_otp():

    data = request.get_json() or {}
    booking_id = data.get("booking_id")

    if not booking_id:
        return jsonify({
            "success": False,
            "message": "Booking ID is required."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT email, booking_verified, booking_status
            FROM bookings
            WHERE booking_id = ?
        """, (booking_id,))

        record = cursor.fetchone()

        if not record:
            return jsonify({
                "success": False,
                "message": "Booking not found."
            }), 404

        if record["booking_verified"]:
            return jsonify({
                "success": False,
                "message": "Booking is already verified."
            }), 400

        if record["booking_status"] == "Completed":
            return jsonify({
                "success": False,
                "message": "Booking is already completed."
            }), 400

        customer_email = record["email"]

        if not customer_email:
            return jsonify({
                "success": False,
                "message": "Customer email is not available."
            }), 400

        otp = generate_otp()
        otp_hash = hash_otp(booking_id, otp)
        expiry = (
            datetime.now() + timedelta(minutes=5)
        ).isoformat()

        send_booking_otp_email(
            customer_email, otp, booking_id
        )

        cursor.execute("""
            UPDATE bookings
            SET booking_otp_hash = ?,
                booking_otp_expires_at = ?,
                booking_verified = 0
            WHERE booking_id = ?
        """, (otp_hash, expiry, booking_id))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "A new OTP has been sent to your email."
        })

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception("Resending booking OTP failed")

        return jsonify({
            "success": False,
            "message": "Unable to resend OTP. Please try again."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# 2. VERIFY BOOKING OTP
# --------------------------------


@app.route("/verify-booking-otp", methods=["POST"])
def verify_booking_otp():

    data = request.get_json() or {}

    booking_id = data.get("booking_id")
    otp = str(data.get("otp", ""))

    if not booking_id or len(otp) != 6 or not otp.isdigit():
        return jsonify({
            "success": False,
            "message": "Enter a valid six-digit OTP."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT booking_otp_hash,
                   booking_otp_expires_at,
                   booking_verified
            FROM bookings
            WHERE booking_id = ?
        """, (booking_id,))

        record = cursor.fetchone()

        if not record:
            return jsonify({
                "success": False,
                "message": "Booking not found."
            }), 404

        if record["booking_verified"]:
            return jsonify({
                "success": True,
                "message": "Booking already verified."
            })

        if not record["booking_otp_hash"]:
            return jsonify({
                "success": False,
                "message": "OTP is not available."
            }), 400

        expiry = datetime.fromisoformat(
            record["booking_otp_expires_at"]
        )

        if datetime.now() > expiry:
            return jsonify({
                "success": False,
                "message": "OTP expired. Please request a new OTP."
            }), 400

        expected_hash = hash_otp(booking_id, otp)

        if not hmac.compare_digest(
            expected_hash,
            record["booking_otp_hash"]
        ):
            return jsonify({
                "success": False,
                "message": "Incorrect OTP."
            }), 400

        cursor.execute("""
            UPDATE bookings
            SET booking_verified = 1,
                booking_otp_hash = NULL,
                booking_otp_expires_at = NULL
            WHERE booking_id = ?
        """, (booking_id,))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Booking verified successfully!"
        })

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception("Booking OTP verification failed")

        return jsonify({
            "success": False,
            "message": "Unable to verify OTP."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# --------------------------------
# 3. GENERATE SERVICE COMPLETION OTP
# --------------------------------



@app.route("/generate-completion-otp", methods=["POST"])
def generate_completion_otp():

    if "user_id" not in session or session.get("user_role") != "worker":
        return jsonify({
            "success": False,
            "message": "Worker login required."
        }), 401

    data = request.get_json() or {}
    booking_id = data.get("booking_id")

    if not booking_id:
        return jsonify({
            "success": False,
            "message": "Booking ID is required."
        }), 400

    connection = None

    try:
        connection = get_db_connection()

        record = connection.execute("""
            SELECT booking_verified, booking_status, email,
                   assigned_worker_id
            FROM bookings
            WHERE booking_id = ?
        """, (booking_id,)).fetchone()

        if not record:
            return jsonify({
                "success": False,
                "message": "Booking not found."
            }), 404

        if record["assigned_worker_id"] != session["user_id"]:
            return jsonify({
                "success": False,
                "message": "This booking is not assigned to you."
            }), 403

        if not record["booking_verified"]:
            return jsonify({
                "success": False,
                "message": "Booking must be verified first."
            }), 400

        if record["booking_status"] == "Completed":
            return jsonify({
                "success": False,
                "message": "Service is already completed."
            }), 400

        customer_email = record["email"]

        if not customer_email:
            return jsonify({
                "success": False,
                "message": "Customer email is unavailable."
            }), 400

        otp = generate_otp()
        otp_hash = hash_otp(booking_id, otp)
        expiry = (datetime.now() + timedelta(minutes=5)).isoformat()

        connection.execute("""
            UPDATE bookings
            SET completion_otp_hash = ?,
                completion_otp_expires_at = ?
            WHERE booking_id = ?
        """, (otp_hash, expiry, booking_id))

        connection.commit()

        send_completion_otp_email(customer_email, otp, booking_id)

        return jsonify({
            "success": True,
            "message": "Completion OTP sent to the customer email."
        })

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception("Completion OTP generation failed")

        return jsonify({
            "success": False,
            "message": "Unable to send completion OTP."
        }), 500

    finally:
        if connection:
            connection.close()


# --------------------------------
# 4. VERIFY SERVICE COMPLETION OTP
# --------------------------------




@app.route("/verify-completion-otp", methods=["POST"])
def verify_completion_otp():

    if "user_id" not in session or session.get("user_role") != "worker":
        return jsonify({
            "success": False,
            "message": "Worker login required."
        }), 401

    data = request.get_json() or {}

    booking_id = data.get("booking_id")
    otp = str(data.get("otp", ""))

    if not booking_id or len(otp) != 6 or not otp.isdigit():
        return jsonify({
            "success": False,
            "message": "Enter a valid six-digit OTP."
        }), 400

    connection = None

    try:
        connection = get_db_connection()

        record = connection.execute("""
            SELECT booking_status, assigned_worker_id,
                   completion_otp_hash, completion_otp_expires_at,
                   email
            FROM bookings
            WHERE booking_id = ?
        """, (booking_id,)).fetchone()

        if not record:
            return jsonify({
                "success": False,
                "message": "Booking not found."
            }), 404

        if record["assigned_worker_id"] != session["user_id"]:
            return jsonify({
                "success": False,
                "message": "This booking is not assigned to you."
            }), 403

        if record["booking_status"] == "Completed":
            return jsonify({
                "success": False,
                "message": "Service is already completed."
            }), 400

        if not record["completion_otp_hash"]:
            return jsonify({
                "success": False,
                "message": "Generate the completion OTP first."
            }), 400

        expiry = datetime.fromisoformat(
            record["completion_otp_expires_at"]
        )

        if datetime.now() > expiry:
            return jsonify({
                "success": False,
                "message": "Completion OTP has expired."
            }), 400

        expected_hash = hash_otp(booking_id, otp)

        if not hmac.compare_digest(
            expected_hash,
            record["completion_otp_hash"]
        ):
            return jsonify({
                "success": False,
                "message": "Incorrect completion OTP."
            }), 400

        connection.execute("""
            UPDATE bookings
            SET booking_status = 'Completed',
                status_updated_at = ?,
                completion_otp_hash = NULL,
                completion_otp_expires_at = NULL
            WHERE booking_id = ?
        """, (
            datetime.now().isoformat(),
            booking_id
        ))

        connection.commit()

        send_status_notification(
            record["email"], booking_id, "Completed"
        )

        return jsonify({
            "success": True,
            "message": "Service completed successfully!"
        })

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception("Completion OTP verification failed")

        return jsonify({
            "success": False,
            "message": "Unable to verify completion OTP."
        }), 500

    finally:
        if connection:
            connection.close()

@app.route("/worker-application", methods=["GET", "POST"])
def worker_application():

    categories = [
        ("cooking", "Cooking & Food"),
        ("cleaning", "Cleaning & Household"),
        ("laundry", "Washing & Laundry"),
        ("moving", "Moving & Shifting"),
        ("electrical", "Electrical Services"),
        ("plumbing", "Plumbing Services"),
        ("appliance", "Appliance Repair"),
        ("gardening", "Gardening & Outdoor Services"),
        ("errands", "Errands & Assistance"),
        ("carpentry", "Carpentry & Furniture"),
        ("painting", "Painting & Home Maintenance"),
        ("beauty", "Beauty & Personal Care"),
        ("mehendi", "Mehendi Services"),
        ("pet", "Pet Care"),
        ("vehicle", "Vehicle Cleaning"),
        ("family", "Child & Family Care"),
        ("event", "Event Assistance"),
        ("pest", "Pest Control")
    ]

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        category = request.form.get("category", "").strip()
        experience = request.form.get("experience", "").strip()

        valid_categories = [item[0] for item in categories]

        valid_experience = [
            "Beginner",
            "1-2 years",
            "3-5 years",
            "Above 5 years"
        ]

        if not all([full_name, email, phone, category, experience]):
            flash("Please fill in all fields.")
            return render_template(
                "worker_application.html",
                categories=categories
            )

        if not phone.isdigit() or len(phone) != 10:
            flash("Enter a valid 10-digit mobile number.")
            return render_template(
                "worker_application.html",
                categories=categories
            )

        if category not in valid_categories or experience not in valid_experience:
            flash("Please select valid application details.")
            return render_template(
                "worker_application.html",
                categories=categories
            )

        connection = get_db_connection()

        try:
            existing_user = connection.execute(
                "SELECT user_id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            existing_application = connection.execute(
                "SELECT application_id FROM worker_applications WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user or existing_application:
                flash("This email is already registered or has an application.")

            else:
                connection.execute("""
                    INSERT INTO worker_applications
                    (full_name, email, phone, category, experience)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    full_name,
                    email,
                    phone,
                    category,
                    experience
                ))

                connection.commit()
                flash("Application submitted successfully! Please wait for admin approval.")

                return redirect(url_for("worker_application"))

        finally:
            connection.close()

    return render_template(
        "worker_application.html",
        categories=categories
    )





@app.route("/worker-bookings")
def get_worker_bookings():

    # Allow only logged-in workers
    if "user_id" not in session or session.get("user_role") != "worker":
        return jsonify({
            "success": False,
            "message": "Worker login required."
        }), 401

    worker_id = session["user_id"]

    # Map category keys to the exact service names in script.js
    category_services = {
        "cooking": [
            "Home Cook",
            "Diet Food Preparation",
            "Party Cook"
        ],
        "cleaning": [
            "Home Cleaning",
            "Kitchen Cleaning",
            "Bathroom Cleaning"
        ],
        "laundry": [
            "Clothes Washing",
            "Ironing",
            "Folding Service"
        ],
        "moving": [
            "House Shifting",
            "Packing & Unpacking",
            "Furniture Shifting"
        ],
        "electrical": [
            "Electrical Wiring",
            "Fan & Light Installation",
            "Electrical Repairs"
        ],
        "plumbing": [
            "Tap & Faucet Repair",
            "Pipe Leakage Repair",
            "Bathroom Plumbing"
        ],
        "appliance": [
            "Washing Machine Repair",
            "Refrigerator Repair",
            "AC Repair"
        ],
        "gardening": [
            "Garden Maintenance",
            "Planting & Gardening",
            "Lawn Mowing"
        ],
        "errands": [
            "Grocery Shopping",
            "Bill Payment Assistance",
            "Document & Parcel Delivery"
        ],
        "carpentry": [
            "Furniture Repair",
            "Furniture Assembly",
            "Wood Polishing"
        ],
        "painting": [
            "Interior Wall Painting",
            "Exterior Wall Painting",
            "Home Maintenance & Repairs"
        ],
        "beauty": [
            "Hair Styling",
            "Facial & Skin Care",
            "Makeup Service"
        ],
        "mehendi": [
            "Bridal Mehendi",
            "Traditional Mehendi",
            "Arabic Mehendi"
        ],
        "pet": [
            "Pet Grooming",
            "Pet Walking",
            "Pet Sitting & Care"
        ],
        "vehicle": [
            "Car Cleaning",
            "Bike Cleaning",
            "Interior Cleaning"
        ],
        "family": [
            "Child Care",
            "Baby Care",
            "Elderly / Old Person Care"
        ],
        "event": [
            "Event Setup Assistance",
            "Guest Assistance",
            "Decoration Assistance"
        ],
        "pest": [
            "General Pest Inspection",
            "Mosquito Control",
            "Termite Inspection"
        ]
    }

    connection = None

    try:
        connection = get_db_connection()

        # Find the categories assigned to this worker
        assignments = connection.execute("""
            SELECT category_key
            FROM worker_services
            WHERE worker_id = ?
        """, (worker_id,)).fetchall()

        service_names = []

        for assignment in assignments:
            category_key = assignment["category_key"]
            service_names.extend(
                category_services.get(category_key, [])
            )

        # No assigned categories means no bookings
        if not service_names:
            return jsonify({
                "success": True,
                "bookings": []
            })

        placeholders = ",".join("?" for _ in service_names)

        query = """
    SELECT
        booking_id,
        customer_name,
        phone,
        email,
        service,
        booking_date,
        start_time,
        end_time,
        days,
        pricing_type,
        address,
        starting_price,
        booking_status
    FROM bookings
    WHERE booking_verified = 1
      AND assigned_worker_id = ?
    ORDER BY booking_id DESC
"""
        bookings = connection.execute(
    query,
    (worker_id,)
).fetchall()

        booking_list = [dict(row) for row in bookings]

        for booking in booking_list:
            booking["booking_date"] = str(booking["booking_date"])
            booking["start_time"] = str(booking["start_time"])
            booking["end_time"] = str(booking["end_time"])

        return jsonify({
            "success": True,
            "bookings": booking_list
        })

    except Exception:
        app.logger.exception("Unable to load worker bookings")

        return jsonify({
            "success": False,
            "message": "Unable to load bookings."
        }), 500

    finally:
        if connection:
            connection.close()

@app.route("/update-worker-status", methods=["POST"])
def update_worker_status():

    if "user_id" not in session or session.get("user_role") != "worker":
        return jsonify({
            "success": False,
            "message": "Worker login required."
        }), 401

    data = request.get_json() or {}
    booking_id = data.get("booking_id")
    new_status = data.get("status")

    allowed_statuses = ["On the Way", "In Progress"]

    if not booking_id or new_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "message": "Invalid booking or status."
        }), 400

    connection = get_db_connection()

    try:
        booking = connection.execute("""
            SELECT email, booking_status, assigned_worker_id
            FROM bookings
            WHERE booking_id = ?
              AND booking_verified = 1
        """, (booking_id,)).fetchone()

        if not booking:
            return jsonify({
                "success": False,
                "message": "Booking not found."
            }), 404

        if booking["assigned_worker_id"] != session["user_id"]:
            return jsonify({
                "success": False,
                "message": "This booking is not assigned to you."
            }), 403

        if booking["booking_status"] == "Completed":
            return jsonify({
                "success": False,
                "message": "Service already completed."
            }), 400

        if new_status == "On the Way" and booking["booking_status"] != "Worker Assigned":
            return jsonify({
                "success": False,
                "message": "Booking must be assigned first."
            }), 400

        if new_status == "In Progress" and booking["booking_status"] != "On the Way":
            return jsonify({
                "success": False,
                "message": "Mark On the Way first."
            }), 400

        connection.execute("""
            UPDATE bookings
            SET booking_status = ?,
                status_updated_at = ?
            WHERE booking_id = ?
        """, (
            new_status,
            datetime.now().isoformat(),
            booking_id
        ))

        connection.commit()

        send_status_notification(
            booking["email"], booking_id, new_status
        )

        return jsonify({
            "success": True,
            "message": "Booking status updated to " + new_status
        })

    except Exception:
        connection.rollback()
        app.logger.exception("Worker status update failed")

        return jsonify({
            "success": False,
            "message": "Unable to update booking status."
        }), 500

    finally:
        connection.close()

@app.route("/customer-booking-status")
def customer_booking_status():

    if "user_id" not in session or session.get("user_role") != "customer":
        return jsonify({
            "success": False,
            "message": "Customer login required."
        }), 401

    connection = get_db_connection()

    try:
        customer = connection.execute("""
            SELECT email
            FROM users
            WHERE user_id = ? AND role = 'customer'
        """, (session["user_id"],)).fetchone()

        if not customer:
            return jsonify({
                "success": False,
                "message": "Customer account not found."
            }), 404

        
        bookings = connection.execute("""
            SELECT
                booking_id,
                service,
                booking_date,
                booking_status,
                status_updated_at,
                payment_amount,
                payment_status,
                payment_method,
                payment_date
            FROM bookings
            WHERE email = ?
              AND booking_verified = 1
            ORDER BY booking_id DESC
        """, (customer["email"],)).fetchall()


        return jsonify({
            "success": True,
            "bookings": [dict(row) for row in bookings]
        })

    finally:
        connection.close()


@app.route("/simulate-payment/<int:booking_id>", methods=["POST"])
def simulate_payment(booking_id):

    if "user_id" not in session or session.get("user_role") != "customer":
        return jsonify({
            "success": False,
            "message": "Customer login required."
        }), 401

    payment_method = request.form.get("payment_method", "").strip()

    if payment_method not in ["UPI", "Card", "Net Banking"]:
        return jsonify({
            "success": False,
            "message": "Invalid payment method."
        }), 400

    connection = get_db_connection()

    try:
        customer = connection.execute("""
            SELECT email
            FROM users
            WHERE user_id = ? AND role = 'customer'
        """, (session["user_id"],)).fetchone()

        if not customer:
            return jsonify({
                "success": False,
                "message": "Customer account not found."
            }), 404

        booking = connection.execute("""
            SELECT booking_id, booking_status, payment_status,
                   payment_amount
            FROM bookings
            WHERE booking_id = ?
              AND email = ?
              AND booking_verified = 1
        """, (booking_id, customer["email"])).fetchone()

        if not booking:
            return jsonify({
                "success": False,
                "message": "Booking not found."
            }), 404

        if booking["booking_status"] != "Completed":
            return jsonify({
                "success": False,
                "message": "Payment is available only after service completion."
            }), 400

        if booking["payment_status"] == "Paid":
            return jsonify({
                "success": False,
                "message": "This booking is already marked as paid."
            }), 400

        amount = float(booking["payment_amount"] or 0)

        if amount <= 0:
            return jsonify({
                "success": False,
                "message": "Invalid payment amount."
            }), 400

        connection.execute("""
            UPDATE bookings
            SET payment_status = 'Paid',
                payment_method = ?,
                payment_date = ?
            WHERE booking_id = ?
              AND email = ?
              AND payment_status != 'Paid'
        """, (
            payment_method,
            datetime.now().isoformat(),
            booking_id,
            customer["email"]
        ))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Simulated payment successful!",
            "booking_id": booking_id,
            "amount": amount,
            "payment_method": payment_method
        })

    except Exception:
        connection.rollback()
        app.logger.exception("Simulated payment failed")
        return jsonify({
            "success": False,
            "message": "Unable to process payment."
        }), 500

    finally:
        connection.close()



@app.route("/admin-dashboard")
def admin_dashboard():

    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:
        bookings = connection.execute("""
            SELECT
                bookings.*,
                users.full_name AS assigned_worker_name
            FROM bookings
            LEFT JOIN users
                ON bookings.assigned_worker_id = users.user_id
                AND users.role = 'worker'
            WHERE bookings.booking_verified = 1
            ORDER BY bookings.booking_id DESC
        """).fetchall()

        completed_bookings = connection.execute("""
            SELECT *
            FROM bookings
            WHERE booking_verified = 1
              AND booking_status = 'Completed'
            ORDER BY booking_id DESC
        """).fetchall()

        worker_options = {}

        for booking in bookings:
            worker_options[booking["booking_id"]] = get_available_workers(
                connection,
                booking["booking_id"]
            )

        return render_template(
            "admin_dashboard.html",
            bookings=bookings,
            worker_options=worker_options,
            completed_bookings=completed_bookings
        )

    finally:
        connection.close()



@app.route("/assign-worker/<int:booking_id>", methods=["POST"])
def assign_worker(booking_id):

    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    worker_id = request.form.get("worker_id", type=int)

    if not worker_id:
        return redirect(url_for("admin_dashboard"))

    connection = get_db_connection()

    try:
        available_workers = get_available_workers(
            connection,
            booking_id
        )

        eligible_worker_ids = [
            worker["user_id"]
            for worker in available_workers
            if worker["availability"] == "Available"
        ]

        if worker_id not in eligible_worker_ids:
            return redirect(url_for("admin_dashboard"))

        connection.execute("""
    UPDATE bookings
    SET assigned_worker_id = ?,
        booking_status = 'Worker Assigned',
        status_updated_at = ?
    WHERE booking_id = ?
      AND booking_verified = 1
""", (
    worker_id,
    datetime.now().isoformat(),
    booking_id
))

        connection.commit()

        return redirect(url_for("admin_dashboard"))

    finally:
        connection.close()

@app.route("/admin-worker-applications")
def admin_worker_applications():

    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:
        applications = connection.execute("""
            SELECT *
            FROM worker_applications
            WHERE application_status = 'Pending'
            ORDER BY applied_at DESC
        """).fetchall()

        return render_template(
            "admin_worker_applications.html",
            applications=applications
        )

    finally:
        connection.close()
        
@app.route("/approve-worker/<int:application_id>", methods=["POST"])
def approve_worker(application_id):

    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    password = request.form.get("password", "")

    if len(password) < 8:
        flash("Temporary password must contain at least 8 characters.")
        return redirect(url_for("admin_worker_applications"))

    category_names = {
        "cooking": "Cooking & Food",
        "cleaning": "Cleaning & Household",
        "laundry": "Washing & Laundry",
        "moving": "Moving & Shifting",
        "electrical": "Electrical Services",
        "plumbing": "Plumbing Services",
        "appliance": "Appliance Repair",
        "gardening": "Gardening & Outdoor Services",
        "errands": "Errands & Assistance",
        "carpentry": "Carpentry & Furniture",
        "painting": "Painting & Home Maintenance",
        "beauty": "Beauty & Personal Care",
        "mehendi": "Mehendi Services",
        "pet": "Pet Care",
        "vehicle": "Vehicle Cleaning",
        "family": "Child & Family Care",
        "event": "Event Assistance",
        "pest": "Pest Control"
    }

    connection = get_db_connection()

    try:
        application = connection.execute("""
            SELECT *
            FROM worker_applications
            WHERE application_id = ?
              AND application_status = 'Pending'
        """, (application_id,)).fetchone()

        if not application:
            flash("Application not found or already processed.")
            return redirect(url_for("admin_worker_applications"))

        category_key = application["category"]

        if category_key not in category_names:
            flash("Invalid service category.")
            return redirect(url_for("admin_worker_applications"))

        existing_user = connection.execute("""
            SELECT user_id FROM users WHERE email = ?
        """, (application["email"],)).fetchone()

        if existing_user:
            flash("A user account already exists with this email.")
            return redirect(url_for("admin_worker_applications"))

        cursor = connection.execute("""
            INSERT INTO users
            (full_name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, 'worker')
        """, (
            application["full_name"],
            application["email"],
            application["phone"],
            generate_password_hash(password)
        ))

        worker_id = cursor.lastrowid

        connection.execute("""
            INSERT INTO worker_services
            (worker_id, category_key, category_name)
            VALUES (?, ?, ?)
        """, (
            worker_id,
            category_key,
            category_names[category_key]
        ))

        connection.execute("""
            UPDATE worker_applications
            SET application_status = 'Approved'
            WHERE application_id = ?
        """, (application_id,))

        connection.commit()

        flash("Worker approved and login account created successfully!")

    except Exception:
        connection.rollback()
        app.logger.exception("Unable to approve worker application")
        flash("Unable to approve this application.")

    finally:
        connection.close()

    return redirect(url_for("admin_worker_applications"))

@app.route("/reject-worker/<int:application_id>", methods=["POST"])
def reject_worker(application_id):

    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:
        cursor = connection.execute("""
            UPDATE worker_applications
            SET application_status = 'Rejected'
            WHERE application_id = ?
              AND application_status = 'Pending'
        """, (application_id,))

        connection.commit()

        if cursor.rowcount > 0:
            flash("Worker application rejected.")
        else:
            flash("Application not found or already processed.")

    except Exception:
        connection.rollback()
        app.logger.exception("Unable to reject worker application")
        flash("Unable to reject this application.")

    finally:
        connection.close()

    return redirect(url_for("admin_worker_applications"))





@app.route("/admin-payments")
def admin_payments():
    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:
        payments = connection.execute("""
            SELECT
                booking_id,
                customer_name,
                phone,
                service,
                payment_amount,
                payment_status,
                payment_method,
                payment_date
            FROM bookings
            WHERE booking_status = 'Completed'
            ORDER BY booking_id DESC
        """).fetchall()

    finally:
        connection.close()

    return render_template(
        "admin_payments.html",
        payments=payments
    )

@app.route("/mark-payment-paid/<int:booking_id>", methods=["POST"])
def mark_payment_paid(booking_id):

    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("admin_login"))

    payment_method = request.form.get("payment_method", "").strip()

    if payment_method not in ["Cash", "UPI", "Card"]:
        flash("Please select a valid payment method.")
        return redirect(url_for("admin_payments"))

    connection = get_db_connection()

    try:
        booking = connection.execute("""
           SELECT booking_status, payment_status
FROM bookings
WHERE booking_id = ?
        """, (booking_id,)).fetchone()

        if not booking or booking["booking_status"] != "Completed":
            flash("Only completed bookings can be marked as paid.")
            return redirect(url_for("admin_payments"))
        if booking["payment_status"] == "Paid":
         flash("This booking has already been paid.")
         return redirect(url_for("admin_payments"))

        connection.execute("""
            UPDATE bookings
            SET payment_status = 'Paid',
                payment_method = ?,
                payment_amount = CASE
                    WHEN payment_amount IS NULL OR payment_amount = 0
                    THEN COALESCE(starting_price, 0)
                    ELSE payment_amount
                END,
                payment_date = ?
            WHERE booking_id = ?
        """, (
            payment_method,
            datetime.now().isoformat(),
            booking_id
        ))

        connection.commit()
        flash("Payment record updated successfully!")

    except Exception:
        connection.rollback()
        app.logger.exception("Payment update failed")
        flash("Unable to update payment.")

    finally:
        connection.close()

    return redirect(url_for("admin_payments"))
# ================= MANAGE CUSTOMERS =================

@app.route("/manage-customers")
def manage_customers():

    if session.get("user_role") != "admin":
        return redirect("/admin-login")

    conn = get_db_connection()

    customers = conn.execute("""
        SELECT
            u.user_id,
            u.full_name,
            u.email,
            u.phone,
            u.created_at,
            COUNT(b.booking_id) AS total_bookings
        FROM users u
        LEFT JOIN bookings b
            ON b.email = u.email
        WHERE u.role = 'customer'
        GROUP BY u.user_id
        ORDER BY u.user_id DESC
    """).fetchall()

    total_customers = conn.execute("""
        SELECT COUNT(*)
        FROM users
        WHERE role = 'customer'
    """).fetchone()[0]

    conn.close()

    return render_template(
        "manage_customers.html",
        customers=customers,
        total_customers=total_customers
    )
from admin_management import create_admin_management_blueprint

admin_management_bp = create_admin_management_blueprint(
    get_db_connection,
    get_available_workers
)

app.register_blueprint(admin_management_bp)

@app.route("/update-booking-status", methods=["POST"])
def update_booking_status():

    if "user_id" not in session or session.get("user_role") != "worker":
        return jsonify({
            "success": False,
            "message": "Worker login required."
        }), 401

    data = request.get_json() or {}
    booking_id = data.get("booking_id")
    new_status = data.get("status")

    allowed_statuses = {
        "On the Way": "Worker Assigned",
        "In Progress": "On the Way"
    }

    if not booking_id or new_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "message": "Invalid booking or status."
        }), 400

    connection = get_db_connection()

    try:
        booking = connection.execute("""
            SELECT booking_status, assigned_worker_id
            FROM bookings
            WHERE booking_id = ?
        """, (booking_id,)).fetchone()

        if not booking:
            return jsonify({
                "success": False,
                "message": "Booking not found."
            }), 404

        if booking["assigned_worker_id"] != session["user_id"]:
            return jsonify({
                "success": False,
                "message": "This booking is not assigned to you."
            }), 403

        expected_status = allowed_statuses[new_status]

        if booking["booking_status"] not in [expected_status, "Pending"] if new_status == "On the Way" else booking["booking_status"] != expected_status:
            return jsonify({
                "success": False,
                "message": "Booking status has changed. Refresh the page."
            }), 400

        connection.execute("""
            UPDATE bookings
            SET booking_status = ?,
                status_updated_at = ?
            WHERE booking_id = ?
              AND assigned_worker_id = ?
        """, (
            new_status,
            datetime.now().isoformat(),
            booking_id,
            session["user_id"]
        ))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Booking status updated successfully.",
            "status": new_status
        })

    except Exception:
        connection.rollback()
        app.logger.exception("Booking status update failed")
        return jsonify({
            "success": False,
            "message": "Unable to update booking status."
        }), 500

    finally:
        connection.close()



if __name__ == "__main__":
    init_db()
    app.run(debug=False, use_reloader=False)
