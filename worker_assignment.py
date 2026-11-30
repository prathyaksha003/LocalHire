
from datetime import datetime, timedelta


# Map each service category to its exact subservices
CATEGORY_SERVICES = {
    "cooking": [
        "Home Cook", "Diet Food Preparation", "Party Cook"
    ],
    "cleaning": [
        "Home Cleaning", "Kitchen Cleaning", "Bathroom Cleaning"
    ],
    "laundry": [
        "Clothes Washing", "Ironing", "Folding Service"
    ],
    "moving": [
        "House Shifting", "Packing & Unpacking", "Furniture Shifting"
    ],
    "electrical": [
        "Electrical Wiring", "Fan & Light Installation",
        "Electrical Repairs"
    ],
    "plumbing": [
        "Tap & Faucet Repair", "Pipe Leakage Repair",
        "Bathroom Plumbing"
    ],
    "appliance": [
        "Washing Machine Repair", "Refrigerator Repair", "AC Repair"
    ],
    "gardening": [
        "Garden Maintenance", "Planting & Gardening", "Lawn Mowing"
    ],
    "errands": [
        "Grocery Shopping", "Bill Payment Assistance",
        "Document & Parcel Delivery"
    ],
    "carpentry": [
        "Furniture Repair", "Furniture Assembly", "Wood Polishing"
    ],
    "painting": [
        "Interior Wall Painting", "Exterior Wall Painting",
        "Home Maintenance & Repairs"
    ],
    "beauty": [
        "Hair Styling", "Facial & Skin Care", "Makeup Service"
    ],
    "mehendi": [
        "Bridal Mehendi", "Traditional Mehendi", "Arabic Mehendi"
    ],
    "pet": [
        "Pet Grooming", "Pet Walking", "Pet Sitting & Care"
    ],
    "vehicle": [
        "Car Cleaning", "Bike Cleaning", "Interior Cleaning"
    ],
    "family": [
        "Child Care", "Baby Care", "Elderly / Old Person Care"
    ],
    "event": [
        "Event Setup Assistance", "Guest Assistance",
        "Decoration Assistance"
    ],
    "pest": [
        "General Pest Inspection", "Mosquito Control",
        "Termite Inspection"
    ]
}


def get_service_category(service_name):
    """Find the category belonging to a service."""

    for category, services in CATEGORY_SERVICES.items():
        if service_name in services:
            return category

    return None


def get_booking_interval(booking):
    """Convert a booking into a start and end datetime."""

    start = datetime.strptime(
        f"{booking['booking_date']} {booking['start_time']}",
        "%Y-%m-%d %H:%M"
    )

    if booking["pricing_type"] == "daily":
        days = int(booking["days"] or 1)
        end = start + timedelta(days=days)

    else:
        end = datetime.strptime(
            f"{booking['booking_date']} {booking['end_time']}",
            "%Y-%m-%d %H:%M"
        )

    return start, end


def has_booking_conflict(connection, worker_id, target_booking):
    """Check whether the worker has an overlapping booking."""

    target_start, target_end = get_booking_interval(target_booking)

    existing_bookings = connection.execute("""
        SELECT *
        FROM bookings
        WHERE assigned_worker_id = ?
          AND booking_verified = 1
          AND booking_status != 'Completed'
          AND booking_id != ?
    """, (worker_id, target_booking["booking_id"])).fetchall()

    for existing in existing_bookings:
        try:
            existing_start, existing_end = get_booking_interval(existing)

            if target_start < existing_end and existing_start < target_end:
                return True

        except (ValueError, TypeError, KeyError):
            # If an existing booking has invalid timing data,
            # do not declare the worker available.
            return True

    return False


def get_available_workers(connection, booking_id):
    """Return qualified workers and their availability."""

    booking = connection.execute("""
        SELECT *
        FROM bookings
        WHERE booking_id = ?
          AND booking_verified = 1
    """, (booking_id,)).fetchone()

    if not booking:
        return []

    category = get_service_category(booking["service"])

    if not category:
        return []

    workers = connection.execute("""
        SELECT DISTINCT
            u.user_id,
            u.full_name,
            u.phone,
            u.email,
            ws.category_name
        FROM users u
        JOIN worker_services ws
            ON u.user_id = ws.worker_id
        WHERE u.role = 'worker'
          AND ws.category_key = ?
        ORDER BY u.full_name
    """, (category,)).fetchall()

    results = []

    for worker in workers:

        busy = has_booking_conflict(
            connection,
            worker["user_id"],
            booking
        )

        results.append({
            "user_id": worker["user_id"],
            "full_name": worker["full_name"],
            "phone": worker["phone"],
            "email": worker["email"],
            "category_name": worker["category_name"],
            "services": CATEGORY_SERVICES[category],
            "availability": "Busy" if busy else "Available"
        })

    return results
