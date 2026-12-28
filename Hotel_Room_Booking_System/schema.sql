CREATE DATABASE IF NOT EXISTS hotel_booking;

USE hotel_booking;

-- CUSTOMER TABLE
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    phone VARCHAR(20) NOT NULL
);

-- ROOM TABLE
CREATE TABLE IF NOT EXISTS rooms (
    room_id INT AUTO_INCREMENT PRIMARY KEY,
    room_number VARCHAR(20) NOT NULL UNIQUE,
    room_type ENUM(
        'Single',
        'Double',
        'Deluxe',
        'Suite'
    ) NOT NULL,
    price_per_night DECIMAL(10,2) NOT NULL,
    status ENUM(
        'Available',
        'Booked',
        'Maintenance'
    ) NOT NULL DEFAULT 'Available'
);

-- BOOKING TABLE
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    room_id INT NOT NULL,
    check_in DATE NOT NULL,
    check_out DATE NOT NULL,
    total_nights INT NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    status ENUM(
        'Booked',
        'Completed',
        'Cancelled'
    ) NOT NULL DEFAULT 'Booked',

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    FOREIGN KEY (room_id)
        REFERENCES rooms(room_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- SAMPLE ROOMS
INSERT IGNORE INTO rooms
(room_number, room_type, price_per_night, status)
VALUES
('301', 'Deluxe', 14000, 'Available'),
('302', 'Double', 5000, 'Available'),
('303', 'Single', 3000, 'Available'),
('304', 'Suite', 22000, 'Available'),
('305', 'Double', 6000, 'Available'),
('306', 'Single', 2500, 'Available'),
('307', 'Deluxe', 12000, 'Available'),
('308', 'Suite', 20000, 'Available');

SELECT * FROM customers;
SELECT * FROM rooms;
SELECT * FROM bookings;