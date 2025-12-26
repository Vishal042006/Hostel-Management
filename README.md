# Hostel-Management
Hostel/PG Management Platform is a web app that digitizes room allocation, tenant details, rent tracking, and maintenance complaints. It provides an admin dashboard, reports, and a clean UI to reduce manual work and improve accuracy for hostel and PG owners.
Hostel / PG Management Platform
📌 Project Overview

The Hostel / PG Management Platform is a full-stack web application designed to simplify and digitize the daily operations of hostel and PG owners. Traditional manual record-keeping often leads to errors, delays, and poor tracking of rooms, tenants, rent, and complaints. This system provides a centralized, digital solution to manage all these activities efficiently.

The platform focuses on ease of use, clean design, and practical functionality suitable for small to medium hostels or PG accommodations.

🎯 Objectives

Automate room and tenant management

Track monthly rent payments and status

Manage maintenance and complaint requests

Provide an admin dashboard with insights

Reduce manual paperwork and errors

🚀 Features

Room listing with availability status

Tenant registration and allocation

Rent tracking with payment history

Maintenance complaint management system

Admin authentication and session handling

Responsive and user-friendly UI

REST API based backend architecture

🛠️ Tech Stack

Frontend: HTML, CSS, JavaScript
Backend: Python (Flask)
Database: SQLite
Tools: VS Code, Git, GitHub

📁 Project Structure
hostel_pg_project/
├── backend/
│   ├── app.py
│   ├── database.db
│   └── venv/
└── frontend/
    ├── login.html
    ├── dashboard.html
    ├── style.css
    └── script.js

⚙️ Setup Instructions
Backend Setup

Navigate to backend folder
cd backend

Activate virtual environment
source venv/bin/activate

Run the Flask server
python3 app.py

Server runs at: http://127.0.0.1:5000

Frontend Setup

Navigate to frontend folder
cd frontend

Start local server
python3 -m http.server 5500

Open in browser
http://127.0.0.1:5500/login.html

🔗 API Integration

The frontend communicates with the backend using REST APIs. All API requests are sent to the Flask server running on port 5000.

📈 Future Enhancements

Role-based access (Admin / Tenant)

Online payment gateway integration

Monthly and yearly financial reports

Notification system (email/SMS)

Deployment to cloud platform

👨‍💻 Author

Developed as part of a Full Stack project to understand backend–frontend integration, database handling, and real-world application design.
