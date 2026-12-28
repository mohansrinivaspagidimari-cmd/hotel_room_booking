import streamlit as st
import pandas as pd
from datetime import date

from database import (
    execute_query,
    fetch_all,
    fetch_one
)

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------
st.set_page_config(
    page_title="Hotel Room Booking System",
    page_icon="🏨",
    layout="wide"
)

st.title("🏨 Hotel Room Booking System")
st.write("Manage customers, rooms and hotel bookings.")

# ----------------------------------
# DATABASE CONNECTION CHECK
# ----------------------------------
try:
    fetch_one("SELECT 1 AS connected")
except Exception as e:
    st.error("Database connection failed!")
    st.write("Check your MySQL password in database.py")
    st.code(str(e))
    st.stop()

# ----------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------
menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Customers",
        "Rooms",
        "Bookings"
    ]
)

# ==================================
# DASHBOARD
# ==================================
if menu == "Dashboard":

    st.header("📊 Dashboard")

    customers = fetch_all(
        "SELECT * FROM customers"
    )

    rooms = fetch_all(
        "SELECT * FROM rooms"
    )

    bookings = fetch_all(
        "SELECT * FROM bookings"
    )

    available_rooms = fetch_all(
        "SELECT * FROM rooms WHERE status = 'Available'"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Customers",
        len(customers)
    )

    col2.metric(
        "Total Rooms",
        len(rooms)
    )

    col3.metric(
        "Available Rooms",
        len(available_rooms)
    )

    col4.metric(
        "Total Bookings",
        len(bookings)
    )

    st.subheader("Recent Bookings")

    recent = fetch_all("""
        SELECT
            b.booking_id,
            c.customer_name,
            r.room_number,
            r.room_type,
            b.check_in,
            b.check_out,
            b.total_amount,
            b.status
        FROM bookings b
        JOIN customers c
            ON b.customer_id = c.customer_id
        JOIN rooms r
            ON b.room_id = r.room_id
        ORDER BY b.booking_id DESC
        LIMIT 10
    """)

    if recent:
        st.dataframe(
            pd.DataFrame(recent),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No bookings available.")


# ==================================
# CUSTOMER MANAGEMENT
# ==================================
elif menu == "Customers":

    st.header("👤 Customer Management")

    operation = st.selectbox(
        "Select Operation",
        [
            "Add Customer",
            "View Customers",
            "Update Customer",
            "Delete Customer"
        ]
    )

    # ADD CUSTOMER
    if operation == "Add Customer":

        st.subheader("Add New Customer")

        name = st.text_input("Customer Name")
        email = st.text_input("Email")
        phone = st.text_input("Phone")

        if st.button("Add Customer"):

            if name.strip() and email.strip() and phone.strip():

                success = execute_query(
                    """
                    INSERT INTO customers
                    (customer_name, email, phone)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        name.strip(),
                        email.strip(),
                        phone.strip()
                    )
                )

                if success:
                    st.success("Customer added successfully!")
                    st.rerun()
                else:
                    st.error("Unable to add customer.")

            else:
                st.warning("Please fill all fields.")

    # VIEW CUSTOMERS
    elif operation == "View Customers":

        st.subheader("All Customers")

        data = fetch_all(
            "SELECT * FROM customers ORDER BY customer_id"
        )

        if data:
            st.dataframe(
                pd.DataFrame(data),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No customers found.")

    # UPDATE CUSTOMER
    elif operation == "Update Customer":

        customers = fetch_all(
            "SELECT * FROM customers ORDER BY customer_id"
        )

        if customers:

            customer_map = {
                f"{c['customer_id']} - {c['customer_name']}":
                c["customer_id"]
                for c in customers
            }

            selected = st.selectbox(
                "Select Customer",
                list(customer_map.keys())
            )

            customer_id = customer_map[selected]

            customer = fetch_one(
                """
                SELECT *
                FROM customers
                WHERE customer_id = %s
                """,
                (customer_id,)
            )

            name = st.text_input(
                "Name",
                value=customer["customer_name"]
            )

            email = st.text_input(
                "Email",
                value=customer["email"]
            )

            phone = st.text_input(
                "Phone",
                value=customer["phone"]
            )

            if st.button("Update Customer"):

                if name.strip() and email.strip() and phone.strip():

                    success = execute_query(
                        """
                        UPDATE customers
                        SET customer_name = %s,
                            email = %s,
                            phone = %s
                        WHERE customer_id = %s
                        """,
                        (
                            name.strip(),
                            email.strip(),
                            phone.strip(),
                            customer_id
                        )
                    )

                    if success:
                        st.success("Customer updated successfully!")
                        st.rerun()
                    else:
                        st.error("Unable to update customer.")

                else:
                    st.warning("Please fill all fields.")

        else:
            st.info("No customers available to update.")

    # DELETE CUSTOMER
    elif operation == "Delete Customer":

        customers = fetch_all(
            "SELECT * FROM customers ORDER BY customer_id"
        )

        if customers:

            customer_map = {
                f"{c['customer_id']} - {c['customer_name']}":
                c["customer_id"]
                for c in customers
            }

            selected = st.selectbox(
                "Select Customer",
                list(customer_map.keys())
            )

            customer_id = customer_map[selected]

            if st.button("Delete Customer", type="primary"):

                success = execute_query(
                    """
                    DELETE FROM customers
                    WHERE customer_id = %s
                    """,
                    (customer_id,)
                )

                if success:
                    st.success("Customer deleted successfully!")
                    st.rerun()
                else:
                    st.error(
                        "Customer cannot be deleted because booking "
                        "records may be linked to this customer."
                    )

        else:
            st.info("No customers available to delete.")


# ==================================
# ROOM MANAGEMENT
# ==================================
elif menu == "Rooms":

    st.header("🛏️ Room Management")

    operation = st.selectbox(
        "Select Operation",
        [
            "Add Room",
            "View Rooms",
            "Update Room",
            "Delete Room"
        ]
    )

    # ADD ROOM
    if operation == "Add Room":

        room_number = st.text_input("Room Number")

        room_type = st.selectbox(
            "Room Type",
            ["Single", "Double", "Deluxe", "Suite"]
        )

        price = st.number_input(
            "Price Per Night",
            min_value=0.0,
            step=100.0
        )

        if st.button("Add Room"):

            if room_number.strip() and price > 0:

                success = execute_query(
                    """
                    INSERT INTO rooms
                    (room_number, room_type, price_per_night)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        room_number.strip(),
                        room_type,
                        price
                    )
                )

                if success:
                    st.success("Room added successfully!")
                    st.rerun()
                else:
                    st.error(
                        "Unable to add room. Room number may already exist."
                    )

            else:
                st.warning("Enter valid room details.")

    # VIEW ROOMS
    elif operation == "View Rooms":

        rooms = fetch_all(
            "SELECT * FROM rooms ORDER BY room_id"
        )

        if rooms:
            st.dataframe(
                pd.DataFrame(rooms),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No rooms found.")

    # UPDATE ROOM
    elif operation == "Update Room":

        rooms = fetch_all(
            "SELECT * FROM rooms ORDER BY room_id"
        )

        if rooms:

            room_map = {
                f"{r['room_id']} - Room {r['room_number']}":
                r["room_id"]
                for r in rooms
            }

            selected = st.selectbox(
                "Select Room",
                list(room_map.keys())
            )

            room_id = room_map[selected]

            room = fetch_one(
                """
                SELECT *
                FROM rooms
                WHERE room_id = %s
                """,
                (room_id,)
            )

            room_number = st.text_input(
                "Room Number",
                value=str(room["room_number"])
            )

            room_types = [
                "Single",
                "Double",
                "Deluxe",
                "Suite"
            ]

            room_type = st.selectbox(
                "Room Type",
                room_types,
                index=room_types.index(room["room_type"])
            )

            price = st.number_input(
                "Price Per Night",
                min_value=0.0,
                value=float(room["price_per_night"]),
                step=100.0
            )

            statuses = [
                "Available",
                "Booked",
                "Maintenance"
            ]

            status = st.selectbox(
                "Status",
                statuses,
                index=statuses.index(room["status"])
            )

            if st.button("Update Room"):

                if room_number.strip() and price > 0:

                    success = execute_query(
                        """
                        UPDATE rooms
                        SET room_number = %s,
                            room_type = %s,
                            price_per_night = %s,
                            status = %s
                        WHERE room_id = %s
                        """,
                        (
                            room_number.strip(),
                            room_type,
                            price,
                            status,
                            room_id
                        )
                    )

                    if success:
                        st.success("Room updated successfully!")
                        st.rerun()
                    else:
                        st.error("Unable to update room.")

                else:
                    st.warning("Enter valid room details.")

        else:
            st.info("No rooms available to update.")

    # DELETE ROOM
    elif operation == "Delete Room":

        rooms = fetch_all(
            "SELECT * FROM rooms ORDER BY room_id"
        )

        if rooms:

            room_map = {
                f"{r['room_id']} - Room {r['room_number']}":
                r["room_id"]
                for r in rooms
            }

            selected = st.selectbox(
                "Select Room",
                list(room_map.keys())
            )

            room_id = room_map[selected]

            if st.button("Delete Room", type="primary"):

                success = execute_query(
                    """
                    DELETE FROM rooms
                    WHERE room_id = %s
                    """,
                    (room_id,)
                )

                if success:
                    st.success("Room deleted successfully!")
                    st.rerun()
                else:
                    st.error(
                        "Room cannot be deleted because booking "
                        "records may be linked to it."
                    )

        else:
            st.info("No rooms available to delete.")


# ==================================
# BOOKING MANAGEMENT
# ==================================
elif menu == "Bookings":

    st.header("📅 Booking Management")

    operation = st.selectbox(
        "Select Operation",
        [
            "Book Room",
            "View Bookings",
            "Update Booking",
            "Cancel Booking"
        ]
    )

    # BOOK ROOM
    if operation == "Book Room":

        customers = fetch_all(
            "SELECT * FROM customers ORDER BY customer_id"
        )

        rooms = fetch_all(
            """
            SELECT *
            FROM rooms
            WHERE status = 'Available'
            ORDER BY room_id
            """
        )

        if not customers:
            st.warning("Please add a customer first.")

        elif not rooms:
            st.warning("No rooms are currently available.")

        else:

            customer_map = {
                f"{c['customer_id']} - {c['customer_name']}":
                c["customer_id"]
                for c in customers
            }

            room_map = {
                f"Room {r['room_number']} - {r['room_type']} - ₹{r['price_per_night']}":
                r["room_id"]
                for r in rooms
            }

            selected_customer = st.selectbox(
                "Customer",
                list(customer_map.keys())
            )

            selected_room = st.selectbox(
                "Available Room",
                list(room_map.keys())
            )

            customer_id = customer_map[selected_customer]
            room_id = room_map[selected_room]

            room = fetch_one(
                """
                SELECT *
                FROM rooms
                WHERE room_id = %s
                """,
                (room_id,)
            )

            check_in = st.date_input(
                "Check-in Date",
                value=date.today(),
                min_value=date.today()
            )

            check_out = st.date_input(
                "Check-out Date",
                value=date.today(),
                min_value=date.today()
            )

            if check_out <= check_in:

                st.error(
                    "Check-out date must be after check-in date."
                )

            else:

                nights = (check_out - check_in).days

                amount = nights * float(
                    room["price_per_night"]
                )

                st.info(f"Total Nights: {nights}")
                st.info(f"Total Amount: ₹{amount:,.2f}")

                if st.button(
                    "Confirm Booking",
                    type="primary"
                ):

                    # IF-ELSE AVAILABILITY CHECK
                    if room["status"] == "Available":

                        success = execute_query(
                            """
                            INSERT INTO bookings
                            (
                                customer_id,
                                room_id,
                                check_in,
                                check_out,
                                total_nights,
                                total_amount,
                                status
                            )
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """,
                            (
                                customer_id,
                                room_id,
                                check_in,
                                check_out,
                                nights,
                                amount,
                                "Booked"
                            )
                        )

                        if success:

                            execute_query(
                                """
                                UPDATE rooms
                                SET status = 'Booked'
                                WHERE room_id = %s
                                """,
                                (room_id,)
                            )

                            st.success(
                                "🎉 Room booked successfully!"
                            )

                            st.rerun()

                        else:
                            st.error("Unable to create booking.")

                    else:
                        st.error("This room is not available.")

    # VIEW BOOKINGS
    elif operation == "View Bookings":

        bookings = fetch_all(
            """
            SELECT
                b.booking_id,
                c.customer_name,
                c.phone,
                r.room_number,
                r.room_type,
                b.check_in,
                b.check_out,
                b.total_nights,
                b.total_amount,
                b.status
            FROM bookings b
            JOIN customers c
                ON b.customer_id = c.customer_id
            JOIN rooms r
                ON b.room_id = r.room_id
            ORDER BY b.booking_id DESC
            """
        )

        if bookings:

            st.dataframe(
                pd.DataFrame(bookings),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No bookings found.")

    # UPDATE BOOKING
    elif operation == "Update Booking":

        bookings = fetch_all(
            "SELECT * FROM bookings ORDER BY booking_id"
        )

        if bookings:

            booking_map = {
                f"Booking {b['booking_id']}":
                b["booking_id"]
                for b in bookings
            }

            selected = st.selectbox(
                "Select Booking",
                list(booking_map.keys())
            )

            booking_id = booking_map[selected]

            booking = fetch_one(
                """
                SELECT *
                FROM bookings
                WHERE booking_id = %s
                """,
                (booking_id,)
            )

            booking_statuses = [
                "Booked",
                "Completed",
                "Cancelled"
            ]

            status = st.selectbox(
                "Booking Status",
                booking_statuses,
                index=booking_statuses.index(
                    booking["status"]
                )
            )

            if st.button("Update Booking"):

                success = execute_query(
                    """
                    UPDATE bookings
                    SET status = %s
                    WHERE booking_id = %s
                    """,
                    (status, booking_id)
                )

                if success:

                    if status == "Cancelled":

                        execute_query(
                            """
                            UPDATE rooms
                            SET status = 'Available'
                            WHERE room_id = %s
                            """,
                            (booking["room_id"],)
                        )

                    elif status == "Booked":

                        execute_query(
                            """
                            UPDATE rooms
                            SET status = 'Booked'
                            WHERE room_id = %s
                            """,
                            (booking["room_id"],)
                        )

                    st.success("Booking updated successfully!")
                    st.rerun()

                else:
                    st.error("Unable to update booking.")

        else:
            st.info("No bookings available to update.")

    # CANCEL BOOKING
    elif operation == "Cancel Booking":

        bookings = fetch_all(
            """
            SELECT
                b.booking_id,
                c.customer_name,
                r.room_number,
                b.room_id,
                b.status
            FROM bookings b
            JOIN customers c
                ON b.customer_id = c.customer_id
            JOIN rooms r
                ON b.room_id = r.room_id
            WHERE b.status = 'Booked'
            ORDER BY b.booking_id
            """
        )

        if bookings:

            booking_map = {
                f"Booking {b['booking_id']} - "
                f"{b['customer_name']} - "
                f"Room {b['room_number']}":
                b["booking_id"]
                for b in bookings
            }

            selected = st.selectbox(
                "Select Booking",
                list(booking_map.keys())
            )

            booking_id = booking_map[selected]

            if st.button(
                "Cancel Booking",
                type="primary"
            ):

                booking = fetch_one(
                    """
                    SELECT room_id
                    FROM bookings
                    WHERE booking_id = %s
                    """,
                    (booking_id,)
                )

                success = execute_query(
                    """
                    UPDATE bookings
                    SET status = 'Cancelled'
                    WHERE booking_id = %s
                    """,
                    (booking_id,)
                )

                if success:

                    execute_query(
                        """
                        UPDATE rooms
                        SET status = 'Available'
                        WHERE room_id = %s
                        """,
                        (booking["room_id"],)
                    )

                    st.success("Booking cancelled successfully!")
                    st.rerun()

                else:
                    st.error("Unable to cancel booking.")

        else:
            st.info("No active bookings available.")