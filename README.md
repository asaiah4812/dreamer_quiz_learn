# LearnPulse AI — AI-Powered Student Learning SaaS Platform

LearnPulse AI is a production-grade Web V1 SaaS platform designed for students and educational institutions. Students can upload course materials (PDF handouts, lecture slides, Microsoft Word documents), which are automatically extracted, processed via AI, summarized, and transformed into interactive revision quizzes.

---

## 🌟 Key Features

* **Multi-Format Document Parsing**:
  * Supports both **PDF (.pdf)** and **Microsoft Word (.docx / .doc)** study materials.
  * Multi-layer extraction using **PyMuPDF**, **pdfplumber**, and **python-docx**.
  * Automated **Tesseract OCR** fallback for scanned PDF documents.

* **AI-Powered Summaries & Quiz Generation**:
  * Extracts key concepts, terminology, and core formulas from course materials.
  * Auto-generates multiple-choice quizzes with detailed answer explanations.

* **Interactive Quiz Experience**:
  * Dynamic quiz interface with instant percentage scoring, timer tracking, and detailed question reviews.

* **SaaS Subscription & Nigerian Naira (NGN) Billing**:
  * **Free Tier** (₦0/month): 5 PDFs • 10 Summaries • 5 Quizzes
  * **Basic Scholar** (₦2,500/month): 30 PDFs • 100 Summaries • 50 Quizzes • OCR Scanned Parsing
  * **Premium Scholar** (₦5,000/month): Unlimited Uploads & Quizzes • 5 GB Cloud Storage
  * Seamless **Paystack Payment Gateway** integration with HMAC SHA-512 webhook signature verification.

* **Dual Storage Backend**:
  * **Cloudinary Cloud Storage** integration (`SmartCloudinaryStorage`) for cloud deployments.
  * Local filesystem storage fallback for offline development.

* **Enterprise Security & Isolation**:
  * User-isolated document storage and strict IDOR (Insecure Direct Object Reference) access control.

---

## 🏗️ Technology Stack

* **Backend Framework**: Django 5.1 & Python 3.13
* **Asynchronous Task Queue**: Celery & Redis
* **Database**: PostgreSQL (Production) / SQLite3 (Development)
* **Cloud Storage**: Cloudinary (`django-cloudinary-storage` / `cloudinary`)
* **Document Processing**: PyMuPDF (`fitz`), `python-docx`, `pdfplumber`, `pytesseract`, `pdf2image`
* **Payment Gateway**: Paystack API & Webhooks
* **Frontend & Styling**: Django Templates, Tailwind CSS, Alpine.js

---

## 📁 Repository Structure

```text
dreamer_quiz_learning/
├── backend/
│   ├── apps/
│   │   ├── accounts/          # User authentication & Student Profile
│   │   ├── ai_processing/     # AI Pipeline, PDF/Docx extractors & Celery tasks
│   │   ├── common/            # Custom storage engines & common utilities
│   │   ├── documents/         # Document uploads, models & views
│   │   ├── learning/          # Student dashboard & study progress
│   │   ├── payments/          # Paystack integration & transaction history
│   │   ├── quizzes/           # Quiz taking interface & scoring engine
│   │   └── subscriptions/     # Subscription plans & usage quota tracking
│   ├── config/                # Django settings, WSGI/ASGI & URL routing
│   ├── requirements/          # Base & production dependencies
│   ├── static/                # CSS, JS vendor libraries (Alpine.js, Tailwind)
│   ├── templates/             # HTML5 templates
│   ├── tests/                 # End-to-end automated test suite
│   └── manage.py
├── deployment/                # Production deployment scripts & Docker setup
├── docker-compose.yml         # Container orchestration (Web, Redis, Celery)
├── .env.example               # Environment variables template
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1. Prerequisites

* **Python 3.11+** (Python 3.13 recommended)
* **Redis Server** (for Celery background tasks)
* **Tesseract OCR & Poppler** (optional, for scanned PDF OCR)

### 2. Environment Setup

Clone the repository and copy the environment template:

```bash
git clone https://github.com/your-username/dreamer_quiz_learning.git
cd dreamer_quiz_learning
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
SECRET_KEY=your_secret_key_here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Storage Engine (local or cloudinary)
STORAGE_PROVIDER=local

# Cloudinary Credentials (if STORAGE_PROVIDER=cloudinary)
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

# Paystack Payment Credentials
PAYSTACK_PUBLIC_KEY=pk_test_xxx
PAYSTACK_SECRET_KEY=sk_test_xxx
```

### 3. Installation & Virtual Environment

Create and activate a virtual environment:

```bash
# Windows (PowerShell)
python -m venv env
.\env\Scripts\Activate.ps1

# Linux/macOS
python3 -m venv env
source env/bin/activate
```

Install backend dependencies:

```bash
pip install -r backend/requirements/base.txt
```

### 4. Database Setup & Plan Seeding

Run migrations and seed default Nigerian Naira subscription plans:

```bash
cd backend
python manage.py migrate
python manage.py seed_plans
python manage.py createsuperuser
```

### 5. Running the Application

Start the Django development server:

```bash
python manage.py runserver
```

In a separate terminal, start the Celery worker for background processing:

```bash
celery -A config worker --loglevel=info
```

Visit **http://127.0.0.1:8000/** in your browser to access LearnPulse AI.

---

## 🧪 Testing & Verification

The project includes an end-to-end automated test suite covering registration, document upload, text extraction, IDOR security, quiz scoring, and Paystack webhooks.

Run the test suite with:

```bash
python backend/manage.py test tests
```

---

## 🐳 Docker Deployment

To run the complete platform using Docker Compose:

```bash
docker-compose up --build -d
```

---

## 📄 License

This project is licensed under the MIT License — see the LICENSE file for details.
