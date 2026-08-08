# 24f2001813

# Trekking Management System

## Project Overview

The Trekking Management System is a web-based application developed as part of the IIT Madras Modern Application Development 1 (MAD 1) project.

The application enables the management of trekking activities through three different user roles:

- Admin
- Trek Staff
- User

The system allows administrators to manage users, staff members, treks, and bookings. Staff members can manage their assigned treks and participants, while users can browse available treks, book treks, and manage their profiles.

---

# Technology Stack

## Backend
- Python
- Flask

## Frontend
- HTML
- Bootstrap 5
- Jinja2 Templates

## Database
- SQLite
- SQLAlchemy ORM

## Authentication
- Flask Sessions
- Werkzeug password hashing
- Role-based access control

---

# Features

## Admin Module

- Admin login
- Dashboard with statistics
  - Total Users
  - Total Staff
  - Total Treks
  - Total Bookings
  - Recent Treks
- Manage Users
  - View users
  - Search users by ID or name
  - Blacklist / Activate users
  - View user booking history
- Manage Staff
  - View staff members
  - Search staff by ID or name
  - Approve staff registration
  - Reject staff registration
  - Blacklist / Activate staff
  - View staff profile
  - View assigned treks
- Manage Treks
  - Add new trek
  - Edit trek details
  - Delete trek
  - Assign staff to treks
  - Search treks
- Manage Bookings
  - View all bookings
  - Search bookings

---

## Staff Module

- Staff registration
- Staff login
- Dashboard with statistics
  - Total Participants
  - Total Assigned Treks
- Edit profile
- View assigned treks
- Update trek status
- Update available slots
- View trek participants
- View all participants assigned to the staff
- Search participants

---

## User Module

- User registration
- User login
- Dashboard with statistics
  - Booked Treks
  - Completed Treks
  - Available Treks
- Browse available treks
- Search treks by location or difficulty
- Book a trek
- Calculate booking amount
- Confirm booking
- Prevent duplicate bookings
- View booking history
- Search bookings
- View booking details
- Edit profile

---

# Database

The application uses SQLite as the database.

Tables:

- User
- StaffProfile
- Trek
- Booking

Relationships are implemented using SQLAlchemy ORM.

---
# Database

The application uses SQLite as the database with SQLAlchemy ORM.

The database tables are:

- User
- StaffProfile
- Trek
- Booking

Relationships between the tables are implemented using SQLAlchemy ORM.

The database is created programmatically when the application is initialized.
---

# Project Structure

- Project/
    - app.py
    - models.py
    - .gitignore
    - controller/
        - admin.py
        - auth.py
        - staff.py
        - user.py
    - static/
        - style.css
    - templates/
        - index.html
        - login.html
        - register.html
        - error.html
        - admin/
            - dashboard.html
            - manage_staff.html
            - manage_trek.html
            - manage_user.html
            - staff_profile.html
            - trek_form.html
            - user_history.html
            - view_booking.html
        - staff/
            - dashboard.html
            - manage_trek.html
            - profile.html
            - trek_participants.html
            - view_user.html
        - user/
            - booking_info.html
            - booking.html
            - browse_trek.html
            - dashboard.html
            - profile.html
            - view_booking.html
    - instance/
        - trekking.db


---

# Error Handling

The application performs validation for various user actions, including:

- Unauthorized access
- Invalid login credentials
- Duplicate email registration
- Duplicate trek booking
- Invalid phone number
- Invalid number of participants
- Trek availability checks
- Slot availability checks
- Empty or invalid form fields
- Booking and user not found

---

# Authentication

- Session-based authentication
- Role-based access control
- Separate dashboards for Admin, Staff, and User
- Unauthorized users cannot access protected routes

---

## Dependencies

The application uses the following Python packages:

- Flask
- Flask-SQLAlchemy
- Werkzeug

Install them using:

```bash
pip install flask flask-sqlalchemy werkzeug
```

---

# How to Run

1. Clone the repository.

2. Install dependencies.

3. Run the application.

4. Open the browser and visit:

```
http://127.0.0.1:5000/
```

---

# Author

**24f2001813**

 Sai Venkatraman S

 Student of IIT Madras

Modern Application Development 1 (MAD 1)