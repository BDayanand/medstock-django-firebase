# 🏥 MedStock — Medical College Inventory Management System

A full-stack inventory management system for medical colleges, built with **React + Vite** (frontend) and **Django REST Framework** (backend), using **Firebase Authentication**.

---

## 📸 Features

| Module | Features |
|---|---|
| **Dashboard** | Live stats, low-stock alerts, monthly issued chart, category breakdown, expiring soon |
| **Inventory** | Add/Edit/Delete items, search & filter, barcode/QR scanner, Export CSV & PDF |
| **Transactions** | Issue, Return & Request items with full audit trail |
| **Suppliers** | Manage supplier contacts and linked inventory items |
| **Departments** | Allocate items to hospital departments, track usage |
| **Expiry & Wastage** | Track expiring/expired items, record wastage with reason |
| **Compliance** | Assign ISO/FDA/WHO compliance standards, track non-compliant items |
| **Notifications** | Real-time low-stock and restock alerts |
| **Audit Logs** | Full action history for every create/update/delete |

---

## 🏗️ Tech Stack

### Frontend
- **React 18** + **Vite 5**
- **React Router DOM v6** — client-side routing
- **Axios** — API communication
- **Firebase JS SDK v10** — authentication
- **Recharts** — dashboard charts
- **React Hot Toast** — notifications
- **html5-qrcode / @zxing** — barcode scanner
- **Vanilla CSS** — styling

### Backend
- **Python 3.14+** + **Django 5.0+**
- **Django REST Framework** — REST API
- **Firebase Admin SDK** — token verification & Firestore database client
- **Firebase Firestore** — primary NoSQL database
- **django-cors-headers** — CORS handling
- **SQLite (:memory:)** — fallback database to satisfy Django internal boot requirements
- **Gunicorn** — production server

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Node.js 18+
- A Firebase project (for authentication)

---

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

---

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env — add your Django secret key and Firebase credentials
```

**Edit `backend/.env`:**
```env
DEBUG=True
DJANGO_SECRET_KEY=your-secret-key-here
PORT=5001
FIREBASE_PROJECT_ID=your-firebase-project-id
FIREBASE_SERVICE_ACCOUNT_JSON={"type":"service_account", ...}
CORS_ORIGINS=http://localhost:5173
```

```bash
# Start backend server
python run.py
# Backend runs at http://localhost:5001

# (Optional) Seed the Firestore database with sample medical items, suppliers, compliance, and allocations
python manage.py seed_data
```

---

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env — add your Firebase config
```

**Edit `frontend/.env`:**
```env
VITE_API_BASE_URL=http://localhost:5001/api
VITE_FIREBASE_API_KEY=your-api-key
VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=your-sender-id
VITE_FIREBASE_APP_ID=your-app-id
```

```bash
npm run dev
# Frontend runs at http://localhost:5173
```

---

### 4. Firebase Setup

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a project → Enable **Authentication** → **Email/Password**
3. Go to **Project Settings → Service Accounts → Generate new private key**
4. Paste the JSON content into `FIREBASE_SERVICE_ACCOUNT_JSON` in `backend/.env`
5. Copy the **Web app config** into `frontend/.env`

---

## 📁 Project Structure

```
project/
├── backend/
│   ├── apps/
│   │   ├── auth_app/        # Firebase token verification, user model
│   │   ├── inventory/       # Inventory items CRUD + export
│   │   ├── transactions/    # Issue / Return / Request
│   │   ├── dashboard/       # Metrics & chart data
│   │   ├── suppliers/       # Supplier management
│   │   ├── departments/     # Department allocations
│   │   ├── expiry/          # Expiry tracking & wastage
│   │   ├── compliance/      # ISO/FDA compliance records
│   │   ├── notifications/   # Alert system
│   │   └── audit/           # Audit log
│   ├── config/              # Django settings & URL routing
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── pages/           # Route-level page components
│   │   ├── components/      # Shared UI components
│   │   ├── services/        # API service functions
│   │   ├── context/         # Auth context (Firebase)
│   │   └── styles/          # CSS files
│   ├── package.json
│   └── .env.example
│
└── README.md
```

---

## 🧪 Running Tests

To run the automated backend integration test suite, execute the following command in the virtual environment from the `backend/` directory:

```bash
cd backend
# Windows:
..\.venv\Scripts\pytest
# macOS/Linux:
../.venv/bin/pytest
```

---

## 🔐 User Roles

| Role | Access |
|---|---|
| **ADMIN** | Full access — manage users, export data, all modules |
| **STAFF** | View inventory, create transactions, view dashboard |

---

## 📜 License

MIT License — free to use for academic and educational purposes.
