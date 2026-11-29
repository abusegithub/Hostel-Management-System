# Hostel Management System

A web-based hostel administration application developed using **Python Flask and MySQL**. The system provides a centralised platform for managing student admissions, hostel rooms, room allocations, attendance, fees, complaints and visitors.

---

## Application Preview

### Dashboard
![Dashboard](screenshots/dashboard.jpeg)

### Student Admission
![Student Admission](screenshots/New%20student%20.jpeg)

### Student Catalogue
![Student Catalogue](screenshots/student%20catalogue.jpeg)

### Room Allocation
![Room Allocation](screenshots/room%20allocation.jpeg)

### Attendance Management
![Attendance](screenshots/attandance.jpeg)

### Login
![Login](screenshots/login.jpeg)

---

## Features

### Dashboard
- Hostel occupancy overview
- Student statistics
- Girls' and boys' hostel capacity
- Fee collection summary
- Open complaint tracking

### Student Management
- New student registration
- Student catalogue
- Student profile management
- Academic and personal information
- Guardian and emergency contact details
- Student search

### Hostel & Room Management
- Separate boys' and girls' hostel inventory
- Floor-wise room organisation
- Room capacity management
- Room allocation
- Occupancy tracking
- Shared facilities management

### Fee Management
- Course-wise annual fee structure
- Two-installment payment schedule
- Partial payment support
- Outstanding fee tracking
- Payment history
- Printable receipts

### Attendance Management
- Daily attendance recording
- Attendance tracking
- Date-wise attendance records

### Additional Modules
- Complaint management
- Visitor registration
- Staff account management
- Role-based access control

---

## User Roles

| Role | Permissions |
|---|---|
| Master Admin | Complete system administration and staff management |
| Principal | Administrative and financial management |
| Manager | Financial and operational management |
| Warden 1 | Hostel operations |
| Warden 2 | Hostel operations |
| Warden 3 | Hostel operations |

---

## Hostel Configuration

| Facility | Capacity |
|---|---:|
| Girls' Hostel | 100 beds |
| Boys' Hostel | 32 beds |
| Total Capacity | 132 beds |

### Girls' Hostel
- 25 student rooms
- 4 beds per room
- Ground and first floors
- 2 libraries
- 1 guest room
- 1 warden office

### Boys' Hostel
- 8 student rooms
- 4 beds per room
- Ground floor
- 1 study room
- 1 guest floor

### Shared Facilities
- One common mess for both hostels

---

## Courses & Fees

| Course | Annual Fee | Installments |
|---|---:|---:|
| BSc Nursing | ₹60,000 | 2 × ₹30,000 |
| GNM | ₹50,000 | 2 × ₹25,000 |

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Database |
| SQLAlchemy | Database ORM |
| HTML5 | Frontend structure |
| CSS3 | Styling |
| JavaScript | Frontend interactions |
| Flask-Login | Authentication |
| Flask-WTF | CSRF protection |

---

## Project Structure

```text
Hostel-Management-System/
│
├── screenshots/
│   ├── dashboard.jpeg
│   ├── New student .jpeg
│   ├── student catalogue.jpeg
│   ├── room allocation.jpeg
│   ├── attandance.jpeg
│   └── login.jpeg
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── images/
│   │   └── lotus.svg
│   └── js/
│       └── app.js
│
├── templates/
│   ├── allocations.html
│   ├── attendance.html
│   ├── base.html
│   ├── complaints.html
│   ├── dashboard.html
│   ├── error.html
│   ├── fees.html
│   ├── login.html
│   ├── receipt.html
│   ├── receipts.html
│   ├── rooms.html
│   ├── setup.html
│   ├── staff.html
│   ├── student_detail.html
│   ├── student_form.html
│   ├── students.html
│   └── visitors.html
│
├── .env.example
├── .gitignore
├── app.py
├── README.md
└── requirements.txt
```

---

## Installation & Setup

### Prerequisites

- Python 3.10 or newer
- XAMPP
- MySQL
- Git
- Visual Studio Code

### 1. Clone the Repository

```bash
git clone https://github.com/abusegithub/Hostel-Management-System.git
```

### 2. Navigate to the Project

```bash
cd Hostel-Management-System
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Create the MySQL Database

Start MySQL using XAMPP.

Open phpMyAdmin and create a database:

```sql
CREATE DATABASE hostel_management_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_general_ci;
```

### 6. Configure Environment Variables

Copy `.env.example` and rename the copy to `.env`.

Configure your database credentials:

```env
SECRET_KEY=your-secure-secret-key
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=hostel_management_db
```

Use your own MySQL credentials.

### 7. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

On the first launch, follow the initial setup process to create the Master Admin and staff accounts.

---

## Security & Validation

- Secure password hashing
- Role-based access control
- CSRF protection
- Server-side form validation
- Indian mobile number validation
- Password complexity requirements
- Protected administrative routes
- Environment-based configuration

---

## Future Improvements

- Student document uploads
- Student profile photographs
- Advanced reports and analytics
- Excel and PDF exports
- Automated fee reminders
- Email notifications
- Database backup and restore
- Enhanced mobile experience

---

## Project Status

Development and testing in progress.

## Author

Developed as a hostel administration and management project.

## Repository

[Hostel Management System](https://github.com/abusegithub/Hostel-Management-System)
