from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)


def create_admin_management_blueprint(
    get_db_connection,
    get_available_workers
):
    admin_management = Blueprint(
        "admin_management",
        __name__
    )

    def admin_required():
        return (
            "user_id" in session
            and session.get("user_role") == "admin"
        )

    @admin_management.route("/admin-management")
    def admin_management_home():

        if not admin_required():
            return redirect(url_for("admin_login"))

        connection = get_db_connection()

        try:
            bookings = connection.execute("""
                SELECT
                    b.*,
                    u.full_name AS assigned_worker_name
                FROM bookings b
                LEFT JOIN users u
                    ON b.assigned_worker_id = u.user_id
                    AND u.role = 'worker'
                WHERE b.booking_verified = 1
                  AND b.booking_status != 'Completed'
                ORDER BY b.booking_id DESC
            """).fetchall()

            worker_options = {}

            for booking in bookings:
                worker_options[booking["booking_id"]] = (
                    get_available_workers(
                        connection,
                        booking["booking_id"]
                    )
                )

            customers = connection.execute("""
                SELECT
                    u.user_id,
                    u.full_name,
                    u.email,
                    u.phone,
                    u.created_at,
                    COUNT(b.booking_id) AS total_bookings
                FROM users u
                LEFT JOIN bookings b
                    ON LOWER(b.email) = LOWER(u.email)
                WHERE u.role = 'customer'
                GROUP BY
                    u.user_id,
                    u.full_name,
                    u.email,
                    u.phone,
                    u.created_at
                ORDER BY u.user_id DESC
            """).fetchall()

            total_customers = len(customers)

            return render_template(
                "admin_management.html",
                bookings=bookings,
                worker_options=worker_options,
                customers=customers,
                total_customers=total_customers
            )

        finally:
            connection.close()

    @admin_management.route(
        "/admin-management/assign-worker/<int:booking_id>",
        methods=["POST"]
    )
    def assign_worker_from_management(booking_id):

        if not admin_required():
            return redirect(url_for("admin_login"))

        worker_id = request.form.get(
            "worker_id",
            type=int
        )

        if not worker_id:
            flash("Please select a worker.", "error")
            return redirect(
                url_for("admin_management.admin_management_home")
            )

        connection = get_db_connection()

        try:
            booking = connection.execute("""
                SELECT booking_id
                FROM bookings
                WHERE booking_id = ?
                  AND booking_verified = 1
                  AND booking_status != 'Completed'
            """, (booking_id,)).fetchone()

            if not booking:
                flash(
                    "Booking not found, not verified, or already completed.",
                    "error"
                )
                return redirect(
                    url_for("admin_management.admin_management_home")
                )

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
                flash(
                    "This worker is not eligible or is already busy.",
                    "error"
                )
                return redirect(
                    url_for("admin_management.admin_management_home")
                )

            connection.execute("""
                UPDATE bookings
                SET assigned_worker_id = ?
                WHERE booking_id = ?
                  AND booking_verified = 1
                  AND booking_status != 'Completed'
            """, (worker_id, booking_id))

            connection.commit()

            flash(
                "Worker assigned successfully!",
                "success"
            )

        except Exception:
            connection.rollback()
            flash(
                "Unable to assign worker. Please try again.",
                "error"
            )

        finally:
            connection.close()

        return redirect(
            url_for("admin_management.admin_management_home")
        )

    return admin_management