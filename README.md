
# StayWise AI – Intelligent Hotel Management System

An enterprise-style Hotel Property Management System (PMS) prototype built using Python, Streamlit, SQLite, Pandas, Plotly and Machine Learning.

StayWise AI is designed to simplify hotel operations through centralized reservation management, guest management, room operations, financial tracking, executive dashboards and AI-assisted business analytics.

## Project Overview

StayWise AI provides a centralized platform for managing the daily operations of a hotel.

The prototype is configured for Grand Stay Hotel, Visakhapatnam, with an initial inventory of 30 rooms across three room categories.

The system combines traditional hotel management functionality with data-driven insights to support operational and business decisions.

## Key Features

### 1. Executive Dashboard
- Hotel performance overview.
- Revenue and booking KPIs.
- Revenue trend visualization.
- Booking source analysis.
- Room occupancy overview.
- Room category performance.
- Recent bookings and payment activity.
- Date-based reporting filters.

### 2. Booking Management
- Create and manage reservations.
- Check room availability.
- Search and filter bookings.
- Manage booking statuses.
- Cancel reservations.
- Prevent overlapping active reservations for the same room.
- View reservation information.

### 3. Guest Management
- Register new guests.
- Prevent duplicate email registrations.
- Search and view guest records.
- View guest booking history.
- Guest segmentation.

### 4. Room Management
- Monitor room inventory and status.
- View room categories and pricing.
- Manage housekeeping tasks.
- Create and track maintenance requests.
- Review room performance information.

### 5. Financial Management
- Record guest payments.
- Track completed and outstanding payments.
- Monitor collected revenue.
- Generate invoice PDFs.
- Export financial information.
- View financial reports.

### 6. AI Analytics Center
- Analyze historical booking demand.
- Generate indicative seven-day booking demand forecasts using Linear Regression.
- Calculate room-category pricing recommendations using demand thresholds.
- Review booking status distribution.
- Analyze cancellations and maintenance activity.
- Identify high-demand room categories.

Note: AI forecasts and pricing recommendations are decision-support features in this prototype. They are not guaranteed predictions or automatically applied room-price changes.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web application |
| SQLite | Relational database |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive visualizations |
| Scikit-learn | Machine learning and forecasting |
| ReportLab | PDF invoice generation |
| Git and GitHub | Version control and project hosting |

## Project Structure

```text
AI_Hotel_Management_System/
│
├── app.py
├── booking_ui.py
├── financial_ui.py
├── guest_ui.py
├── room_ui.py
├── ai_analytics_ui.py
│
├── database/
│   ├── __init__.py
│   ├── db_setup.py
│   ├── booking_service.py
│   └── hotel.db
│
├── data/
│   └── rooms.csv
│
├── reports/
├── requirements.txt
└── README.md
```

## Initial Hotel Configuration

| Room Category | Number of Rooms | Price Per Night |
|---|---:|---:|
| Standard | 10 | ₹2,000 |
| Deluxe | 15 | ₹3,500 |
| Suite | 5 | ₹6,000 |
| Total | 30 | — |

## Database Design

The application uses SQLite for persistent data storage.

Main database tables:

- `rooms` – Room inventory, categories, prices and statuses.
- `guests` – Guest registration and contact information.
- `bookings` – Reservation details and booking statuses.
- `payments` – Payment records and transaction statuses.
- `housekeeping` – Housekeeping task records.
- `maintenance_requests` – Room maintenance tracking.

The booking database logic includes validation to prevent overlapping active reservations for the same room.

## Installation and Setup

### Prerequisites

- Python 3.10 or higher.
- pip package manager.
- Visual Studio Code or another Python IDE.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Lithesh1828/YOUR_REPOSITORY.git
cd AI_Hotel_Management_System
```

Replace the repository URL with your actual GitHub repository URL.

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Initialize the Database

```bash
python -m database.db_setup
```

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application should open in your browser.

## Important Notes

- The database is stored locally using SQLite.
- Keep the existing database file if you want to retain previously entered hotel records.
- The initial room inventory is imported from `data/rooms.csv`.
- This is an internship-level prototype, not a production-ready hotel platform.
- Production deployment would require additional security controls, authentication, role-based access, backups, audit logging and stronger transaction/payment integrations.

## Future Enhancements

- Role-based access for administrators, receptionists and finance staff.
- Secure authentication and authorization.
- Real payment gateway integration.
- Email and SMS reservation notifications.
- Advanced demand forecasting using larger historical datasets.
- Dynamic pricing based on occupancy, seasonality and market conditions.
- Cloud database and deployment.
- Automated operational reports.

## Project Objective

The objective of StayWise AI is to demonstrate how software engineering, database management, data analytics and machine learning can be combined to build an intelligent hotel management platform.

---
**StayWise AI – Intelligent Hotel Management System**
