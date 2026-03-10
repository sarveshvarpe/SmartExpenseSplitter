# System Architecture: Smart Expense Splitter

The Smart Expense Splitter is built using a modern, scalable 3-tier web architecture.

## 1. Client Layer (Frontend)
- **Tech**: HTML5, CSS3, JavaScript, Bootstrap/Tailwind CSS, Chart.js.
- **Role**: Serves the user interface, manages client-side interactions, form validations, charting for analytics, and authenticates requests using JWT (JSON Web Tokens) stored in local storage or HTTP-only cookies.
- **Communication**: Communicates with the backend REST API via standard HTTP requests (AJAX/Fetch).

## 2. Web & Application Server Layer (Backend)
- **Web Server**: Nginx
  - **Role**: Acts as a reverse proxy, handling incoming HTTP/HTTPS traffic, serving static files directly (CSS, JS, images), and routing API/dynamic requests to the application server.
- **Application Server**: Gunicorn
  - **Role**: A Python WSGI HTTP Server that runs multiple worker processes to safely execute the Flask application concurrently.
- **Framework**: Flask
  - **Role**: Implements the business RESTful API and core business logic securely. Follows a modular monolith pattern (Models, Routes, Services).

## Services Breakdown (Modular Monolith)
The logic is cleanly decoupled into specialized services:
- **Auth Service**: Handles Registration, Login, and JWT generation/validation securely (using bcrypt).
- **User & Friend Service**: Manages user profiles and peer-to-peer relationships.
- **Group Service**: Manages group lifecycles and membership.
- **Expense Service**: Handles expense creation and delegates splitting logic.
- **Balance Engine**: Calculates who owes whom, reducing multiple debts into the least number of transactions using the "Min Cash Flow Algorithm".
- **OCR Service**: Processes uploaded receipts to extract items, totals, and vendors (via Tesseract).
- **Payment Service**: Integrates with Razorpay for online real-money settlements and webhook callbacks.
- **Analytics Service**: Aggregates spending data historically and categorically.

## 3. Data Layer
- **Relational Database**: PostgreSQL
  - **Role**: The single source of truth for the application. Optimized for relations, ACID compliance, storing user, expense, and transaction metadata.
- **ORM**: SQLAlchemy
  - **Role**: Abstraction layer allowing interaction with PostgreSQL natively via Python objects.
- **Migrations**: Alembic (Flask-Migrate)
  - **Role**: Version control for database schema changes.

## 4. File Storage Layer
- **File System / S3**: Used to store user profile pictures and uploaded receipt images for the OCR service to process asynchronously or synchronously.

## Overall Request Flow
1. User interacts with UI (Browser).
2. Request hits Nginx (which serves static assets immediately).
3. API requests pass to Gunicorn -> Flask.
4. Flask Routes validate requests via Auth mechanism.
5. Routes forward processing to specific Services.
6. Services query/update PostgreSQL via SQLAlchemy ORM.
7. Services integrate externally (Razorpay, OCR API).
8. Results bubble up as JSON to the Browser.
