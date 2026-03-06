# GatePass Pro 🛡️

GatePass Pro is a comprehensive **role-based entry management system**
built with **Django and Django REST Framework**.\
It streamlines the **request, approval, and verification process** for
visitors, employees, vehicles, and material movement using **QR code
automation**.

------------------------------------------------------------------------

## 🚀 Key Features

### 🔐 Role-Based Access Control (RBAC)

Distinct interfaces and permissions for: - Requesters - Approvers
(Managers) - Security Personnel - Administrators

### 📄 Dynamic Pass Types

Specialized workflows for: - Visitors - Employees - Materials
(Returnable / Non-returnable) - Vehicles

### 📷 Automated QR Generation

Every pass automatically generates a **unique QR code** upon creation
for **touchless security scanning**.

### 🪪 Identity Verification

Supports uploading and storing: - Identity documents (Aadhar, PAN,
etc.) - Visitor photographs

### 📊 Real-time Analytics

Dashboard with live statistics: - Currently Inside - Pending Approvals -
Daily Entry Logs

### 📝 Audit Logging

Detailed tracking of: - Entry events - Exit events - Timestamped
movement logs

------------------------------------------------------------------------

# 🛠️ Tech Stack

### **Backend & Frameworks**
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Django](https://img.shields.io/badge/django-%23092e20.svg?style=for-the-badge&logo=django&logoColor=white)
![DjangoREST](https://img.shields.io/badge/DJANGO-REST-ff1709?style=for-the-badge&logo=django&logoColor=white)

### **Frontend**
![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
![Bootstrap](https://img.shields.io/badge/bootstrap-%238511FA.svg?style=for-the-badge&logo=bootstrap&logoColor=white)

### **Database & Tools**
![Postgres](https://img.shields.io/badge/postgres-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)
![Git](https://img.shields.io/badge/git-%23F05033.svg?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/github-%23121011.svg?style=for-the-badge&logo=github&logoColor=white)

------------------------------------------------------------------------

# 📂 Project Structure

    gatepass/
    │
    ├── accounts/          # Custom User model with role definitions
    ├── core/              # Main logic: models, views, templates, utilities
    ├── media/             # Generated QR codes and uploaded ID proofs
    ├── myproject/         # Project configuration (settings, urls, wsgi)
    └── manage.py          # Django management utility

------------------------------------------------------------------------

# ⚙️ Installation & Setup

## 1️⃣ Clone the Repository

``` bash
git clone https://github.com/kuldeep2216/gatepass.git
cd gatepass
```

## 2️⃣ Create Virtual Environment

``` bash
python -m venv venv
```

Activate Environment

Windows

``` bash
venv\Scripts\activate
```

Linux / Mac

``` bash
source venv/bin/activate
```

## 3️⃣ Install Dependencies

``` bash
pip install -r requirements.txt
```

## 4️⃣ Database Configuration

Ensure **PostgreSQL** is running and create a database:

Database Name: `gatepass`

Update database credentials in:

`myproject/settings.py`

Example:

``` python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'gatepass',
        'USER': 'postgres',
        'PASSWORD': 'Pass@123',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 5️⃣ Run Migrations

``` bash
python manage.py migrate
```

## 6️⃣ Create Superuser

``` bash
python manage.py createsuperuser
```

## 7️⃣ Run Development Server

``` bash
python manage.py runserver
```

Open in browser:

    http://127.0.0.1:8000

------------------------------------------------------------------------

# 🛡️ Role Workflow

### 👤 Requester

-   Submits pass requests
-   Uploads visitor details and ID proof
-   Tracks approval status

### 👨‍💼 Approver (Manager)

-   Reviews pending requests
-   Adds remarks
-   Approves or rejects requests

### 🛂 Security

-   Scans QR codes at gate
-   Authorizes entry
-   Processes exit check-out

### ⚙️ Administrator

-   Manages users and roles
-   Oversees all passes
-   Manages gate locations
-   Exports entry/exit reports

------------------------------------------------------------------------

# 👨‍💻 Developed By

**Kuldeep Bhanderi**

GitHub: https://github.com/kuldeep2216

------------------------------------------------------------------------

⭐ If you like this project, consider giving it a star on GitHub!
