# Smart Expense Splitter

A production-ready web application for tracking shared expenses, optimizing group balances, uploading receipts using OCR, and settling via Razorpay payments.

## Features
- **Authentication**: JWT-based Auth
- **Groups & Friends**: Manage connections and trip/event groups
- **Expense Splitting**: Support for Equal, Percentage, Exact, and Share-based splits
- **Balance Minimization**: Built-in algorithmic engine (Min Cash Flow) to minimize total transactions across a group
- **Receipt OCR**: Upload receipt images, automatically extract amounts and vendor names via Tesseract OCR
- **Payments**: Razorpay Gateway Integration to seamlessly settle balances inside the app
- **Analytics**: Chart.js visual breakdowns of personal and group spending categories
- **Scalable Architecture**: Dockerized multi-container setup with Nginx reverse proxy, Gunicorn WSGI, and PostgreSQL

---

## Local Setup (Docker)

1. **Clone & Configuration**
   Copy the project. Create a `.env` file from the provided environment templates if needed, or rely on `docker-compose.yml` defaults for testing.

2. **Run with Docker Compose**
   ```bash
   docker-compose up -d --build
   ```
   *This commands builds the image, installs Tesseract, brings up Postgres, runs Database migrations (via `flask db upgrade` in the wait-script), and starts Nginx & Gunicorn.*

3. **Access Application**
   Visit `http://localhost:80` in your browser.

---

## Local Setup (Without Docker)

1. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install Requirements**
   ```bash
   # Make sure Tesseract-OCR is installed on your OS first!
   pip install -r requirements.txt
   ```

3. **Database**
   Install PostgreSQL, create a DB named `smart_expense`.
   ```bash
   # Set environments
   export FLASK_ENV=dev
   export DATABASE_URL=postgresql://user:password@localhost/smart_expense
   ```

4. **Initialize Database**
   ```bash
   flask db init
   flask db migrate -m "Init"
   flask db upgrade
   ```

5. **Run Application**
   ```bash
   python run.py
   ```

---

## Cloud Deployment Guide

### Option 1: Render / Railway (Easiest)
Platforms like Render or Railway provide managed Postgres and straightforward Docker deployments.
1. Create a managed PostgreSQL database.
2. Link your GitHub repository.
3. Set the Environment Variables:
   - `DATABASE_URL` (from the DB step)
   - `JWT_SECRET_KEY`
   - `SECRET_KEY`
   - `RAZORPAY_KEY_ID`
   - `RAZORPAY_KEY_SECRET`
4. Deploy the `Dockerfile` directly from the root. Railway/Render will automatically build the `python:3.11-slim` image, install Tesseract via `apt-get`, and run Gunicorn.

### Option 2: AWS EC2 via Docker Compose
1. Provision an Ubuntu EC2 instance.
2. Install Docker and Docker Compose on the instance.
3. Clone the code repository to the instance.
4. Modify `docker-compose.yml` production secrets (or use an `.env` file).
5. Run:
   ```bash
   sudo docker-compose -f docker-compose.yml up -d --build
   ```
6. Ensure Security Groups allow HTTP (80) and HTTPS (443) traffic. Point an Elastic IP or Domain A-record to the instance.

### Option 3: AWS ECS / EKS (Enterprise)
1. Push the Docker image to a container registry like Amazon ECR.
2. Create an RDS (Managed Postgres) database.
3. Create an ECS Task Definition mapping port 5000 and assigning environment variables secretly via AWS Secrets Manager.
4. Place an Application Load Balancer in front of the ECS Service replacing Nginx.

---

## System Architecture Overview

1. **Presentation Layer**: Bootstrap 5 + Vanilla JS dynamically updating via REST API polling.
2. **Reverse Proxy**: Nginx caches statically and distributes load.
3. **Application Server**: Gunicorn orchestrates multiple Flask app workers.
4. **Backend Core**: Modular Flask monolith grouping logic into independent Services (`AuthService`, `ExpenseService`, `BalanceService`, `OCRService`).
5. **Persistence**: Relational ACID storage modeled via SQLAlchemy models on Postgres.
