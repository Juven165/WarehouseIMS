# Warehouse IMS (Inventory Management System)

A multi-role Warehouse Inventory Management System built with **Python** and **Django**. Designed to streamline warehouse operations by separating workflows across **Supplier**, **Staff**, and **Admin** panels.

## Features

### Supplier Panel
- View total, pending, and completed deliveries
- Submit new deliveries with reference numbers and notes
- Track recent delivery statuses (`Pending`, `Approved`, `Rejected`)
- Create/update profile

### Staff Panel
- Monitor total products, low-stock items, out-of-stock items, and daily transactions
- Manage products, categories, and suppliers
- Process `Stock In`, `Stock Out`, and `Adjustment` workflows
- View pending approvals and stock transaction history
- Create/update profile

### Admin Panel
- Oversee system-wide stats (total users, products, low-stock alerts, pending approvals)
- Manage users, products, categories, and suppliers
- Approve or reject stock transactions
- Monitor recent system activity logs and generate reports
- Create/update profile

## Tech Stack
- **Backend:** Python, Django
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Database:** SQLite (local development) / PostgreSQL-ready

## 📸 Screenshots
### Supplier
![Homepage](screenshots/supplier.png)

### Staff
![Homepage](screenshots/staff.png)
![Homepage](screenshots/staff2.png)

### Admin
![Homepage](screenshots/admin.png)

## 👨‍💻 Developed By

**Juven T. Pinoy**

Bachelor of Science in Information Technology

Carlos Hilado Memorial State University

Class of 2025

## Setup & Installation

```bash
# 1. Clone the repository
git clone https://github.com/Juven165/WarehouseIMS.git
cd WarehouseIMS

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py migrate

# 5. Start the development server
python manage.py runserver
