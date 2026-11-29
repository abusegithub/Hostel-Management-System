# Hostel Management System

A web-based hostel administration system built with Python Flask and MySQL to simplify and manage daily hostel operations.

The application provides a centralised platform for managing student admissions, hostel rooms, room allocations, attendance, fees, complaints and visitors.

## Features

### Dashboard
- Hostel occupancy overview
- Student statistics
- Room capacity information
- Fee collection summary
- Complaint tracking

### Student Management
- Register new students
- Maintain student records
- Search and view student profiles
- Manage academic and guardian information
- Support for BSc Nursing and GNM courses

### Hostel & Room Management
- Separate boys' and girls' hostel inventory
- Room capacity tracking
- Floor-wise room organisation
- Room allocation and occupancy management
- Shared facility records

### Fee Management
- Course-wise annual fee structure
- Two-installment fee schedule
- Partial payment support
- Outstanding balance tracking
- Printable payment receipts

### Attendance Management
- Record student attendance
- View attendance records
- Track attendance by date

### Additional Modules
- Complaint management
- Visitor registration
- Staff account management
- Role-based access control

## User Roles

| Role | Access |
|---|---|
| Master Admin | Full system administration and staff management |
| Principal | Administrative and financial access |
| Manager | Financial and operational access |
| Wardens | Hostel operations and student management |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Database |
| SQLAlchemy | Database ORM |
| HTML5 | Page structure |
| CSS3 | Styling |
| JavaScript | Frontend interactions |
| Flask-Login | Authentication |
| Flask-WTF | Form security |

## Project Structure

```text
Hostel_Management_System/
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

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/abusegithub/Hostel-Management-System.git
```

### 2. Open the project

```bash
cd Hostel-Management-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure MySQL

Start MySQL through XAMPP.

Open phpMyAdmin and create a database named:

```sql
CREATE DATABASE hostel_management_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_general_ci;
```

### 6. Configure environment variables

Copy `.env.example` and rename the copy to `.env`.

Update the database configuration:

```env
SECRET_KEY=your-secure-secret-key
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=hostel_management_db
```

Use your own database credentials.

### 7. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

On the first launch, follow the initial setup process to create the Master Admin and staff accounts.

## Security

- Password hashing
- Role-based access control
- CSRF protection
- Server-side form validation
- Indian mobile number validation
- Protected administrative routes
- Environment-based configuration

## Database

The application uses MySQL for persistent storage.

Database tables are initialised by the application on first launch.

Always back up your database before making schema changes.

## Future Improvements

- Student document management
- Student profile photographs
- Advanced reports and analytics
- Excel and PDF exports
- Automated fee reminders
- Email notifications
- Database backup and restore
- Improved mobile experience

## Project Status

Development and testing in progress.

## Author

Developed as a hostel administration and management project.

## License

This project is currently available for educational and development purposes. A formal open-source licence has not yet been selected.

## Application Preview

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Student Admission
![Student Admission](screenshots/student-admission.png)

### Student Catalogue
![Student Catalogue](screenshots/student-catalogue.png)

### Hostel & Room Management
![Hostel Rooms](screenshots/rooms.png)

### Room Allocation
![Room Allocation](screenshots/room-allocation.png)

### Fee Management
![Fee Management](screenshots/fees.png)

### Attendance
![Attendance](screenshots/attendance.png)
