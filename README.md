# Retail Management System

A full-stack retail management and business analytics application
designed to help retail managers monitor sales, manage transactions,
track employee performance, and improve operational efficiency
and store performance.

Built using Python, FastAPI, Streamlit, and PostgreSQL,
with cloud deployment through Render, Supabase, and
Streamlit Community Cloud.

## Project Overview

The Retail Management System integrates essential retail operations
into a centralized application. It provides an interactive dashboard,
transaction management, customer traffic tracking, employee performance
monitoring, sales goal management, business reporting, and intelligent
business analysis and actionable recommendations.

The application uses a layered architecture that separates the user
interface, API, business logic, and database.

## Project Motivation

This project was inspired by my professional experience in retail
management, where monitoring sales performance, customer conversion,
employee productivity, and daily sales goals is an essential part
of store operations.

I wanted to combine my practical retail experience with my computer
engineering education to develop a software solution that addresses
real world business challenges.

## Live Demo

Explore the Retail Management System through the deployed web application.

- **Live Application:** [Retail Management System](https://retail-management-system.streamlit.app)
- **Backend API:** [FastAPI Backend](https://retail-management-system-api.onrender.com)
- **API Documentation:** [Swagger UI](https://retail-management-system-api.onrender.com/docs)

### Hosting and Demo Limitations

- The application is deployed using free cloud hosting services.
- The frontend is hosted on Streamlit Community Cloud.
- The backend is hosted on Render.
- The PostgreSQL database is hosted on Supabase.
- Database records persist across backend restarts and redeployments.
- The backend may take a minute or longer to start after inactivity.
- Cloud services are subject to free-tier resource and availability limits.
- The public demo does not currently implement user authentication.
- Demo records may be viewed or modified by other users.
- Please use fictional employee, customer, and transaction data only.


## Key Features

### 1. Store Dashboard

- Daily net sales monitoring
- Total transactions and units sold
- Customer traffic and conversion rate
- Average Transaction Value (ATV)
- Units Per Transaction (UPT)
- Store sales goal achievement
- Hourly sales visualization

### 2. Sales and Transactions

- Employee selection
- Product entry and shopping cart management
- Product quantity and price management
- Discount and tax calculations
- Transaction processing
- Unique transaction identifiers
- Receipt generation and download
- Transaction history and search

### 3. Customer Traffic and Conversion

- Hourly customer traffic recording
- Daily customer traffic monitoring
- Hourly and daily conversion calculations
- Traffic history
- Customer traffic visualization
- Simulated customer traffic generation for demonstrations

### 4. Employee Performance

- Employee registration
- Individual employee sales goals
- Employee sales performance tracking
- Goal achievement calculations
- Employee performance comparison
- Employee leaderboard

### 5. Store Sales Goals

- Daily store sales goal management
- Sales goal updates
- Goal achievement tracking
- Remaining sales calculations
- Historical sales goal performance

### 6. Reports and Analytics

- Daily sales reports
- Weekly sales reports
- Monthly sales reports
- Custom date-range reports
- Business performance analysis
- CSV report downloads

### 7. AI Business Assistant

- Automated daily business insights
- Sales performance analysis
- Employee performance insights
- Sales goal recommendations
- Rule-based responses to business questions

The assistant uses rule based business logic and performance metrics
rather than an external large language model.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | REST API development |
| Streamlit | Interactive frontend |
| PostgreSQL | Persistent relational database |
| Supabase | Cloud database hosting |
| Psycopg | Python-to-PostgreSQL communication |
| Python-dotenv | Environment variable configuration |
| Pydantic | API data validation |
| Pandas | Data processing and reporting |
| Requests | Frontend-to-backend communication |
| Uvicorn | ASGI application server |
| HTML and CSS | User interface styling |
| TOML | Application theme configuration |
| Render | Backend cloud hosting |
| Streamlit Community Cloud | Frontend cloud hosting |
| Git | Version control |
| GitHub | Source code hosting |
| PyCharm | Development environment |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Frontend - Streamlit Cloud]
    B <-->|HTTP and JSON| C[FastAPI Backend - Render]
    C --> D[Business Logic]
    C --> E[Database Layer - Psycopg]
    E <-->|SQL| F[(PostgreSQL - Supabase)]
    D --> C
```

### Frontend Layer

The Streamlit frontend provides an interactive interface for managing
retail operations, displaying business metrics, processing transactions,
and generating reports.

### API Layer

The FastAPI backend exposes REST API endpoints that handle frontend
requests, validate incoming data, execute business operations,
and return structured JSON responses.

### Business Logic Layer

The business logic layer contains reusable functions for retail
performance calculations, transaction processing, sales analysis,
and business recommendations.

### Database Layer

PostgreSQL provides persistent relational storage for employees,
transactions, customer traffic, and sales goals.

The database is hosted on Supabase and accessed through Psycopg,
allowing the local and deployed applications to connect to the
same centralized database when configured with the same connection URL.

Database credentials are managed securely through environment
variables rather than being hardcoded into the source code.

The cloud database preserves records across backend restarts
and redeployments.

## Database Design

| Table | Purpose |
|---|---|
| employees | Employee information |
| employee_sales_goals | Individual employee sales goals |
| transactions | Transaction records |
| transaction_items | Products associated with transactions |
| customer_traffic | Customer traffic records |
| store_sales_goals | Daily store sales goals |

The database layer uses parameterized SQL queries, primary keys,
foreign key relationships, and transaction management.

## API Documentation

The backend contains 29 API endpoints supporting the application's
seven functional modules.

Selected API endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application status |
| GET | /dashboard/{date} | Store dashboard |
| GET | /employees | Retrieve employees |
| POST | /employees | Register an employee |
| GET | /transactions | Retrieve transactions |
| POST | /transactions | Process a transaction |
| GET | /transactions/{transaction_id} | Retrieve a transaction |
| GET | /customer-traffic/{date} | Daily customer traffic |
| PUT | /customer-traffic/{date}/{hour} | Record customer traffic |
| GET | /store-sales-goals | Retrieve store goals |
| PUT | /store-sales-goals/{date} | Set a store sales goal |
| GET | /reports/daily/{date} | Daily sales report |
| GET | /reports/weekly/{date} | Weekly sales report |
| GET | /reports/monthly/{date} | Monthly sales report |
| GET | /ai/daily-insights/{date} | Daily business insights |

Interactive API documentation is available through Swagger UI:

http://127.0.0.1:3125/docs

## Retail Performance Metrics

| Metric | Formula |
|---|---|
| Conversion Rate | Transactions / Customer Traffic x 100 |
| Average Transaction Value (ATV) | Net Sales / Transactions |
| Units Per Transaction (UPT) | Units Sold / Transactions |
| Goal Achievement | Net Sales / Sales Goal x 100 |
| Remaining Sales | Sales Goal - Net Sales, floored at zero |

The application handles invalid inputs and unavailable data to avoid
misleading business performance calculations.

## Project Structure

    retail-management-system/
    |
    |-- .streamlit/
    |   |-- config.toml
    |
    |-- assets/
    |   |-- style.css
    |
    |-- screenshots/
    |   |-- dashboard_1.png
    |   |-- dashboard_2.png
    |   |-- transactions_1.png
    |   |-- transactions_2.png
    |   |-- customer_traffic.png
    |   |-- employee_performance_1.png
    |   |-- employee_performance_2.png
    |   |-- store_goals.png
    |   |-- reports.png
    |   |-- ai_assistant.png
    |
    |-- frontend.py
    |-- api.py
    |-- database.py
    |-- main.py
    |-- test_database.py
    |-- test_kpis.py
    |-- traffic_count_test.py
    |-- requirements.txt
    |-- .gitignore
    |-- README.md

### File Responsibilities

| File | Responsibility |
|---|---|
| frontend.py | Streamlit user interface |
| api.py | FastAPI endpoints and request validation |
| database.py | PostgreSQL database operations and connection management |
| main.py | Business logic and CLI application |
| style.css | Custom application styling |
| config.toml | Streamlit theme configuration |
| requirements.txt | Python dependencies |
| test_database.py | Database testing |
| test_kpis.py | Performance metric testing |
| traffic_count_test.py | Customer traffic testing |

## Installation and Setup

### Prerequisites

- Python 3.13
- Git
- A PostgreSQL database hosted on Supabase
- A valid PostgreSQL connection string
- Internet connection for dependency installation and database access

### 1. Clone the Repository

```bash
git clone https://github.com/Bansilbhanderi/retail-management-system.git
cd retail-management-system
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

For macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the PostgreSQL Database

Create a PostgreSQL database using Supabase.

Obtain the PostgreSQL session pooler connection string from
the Supabase project dashboard.

Create a `.env` file in the root directory of the project.

Add the following environment variable:

```env
DATABASE_URL=postgresql://USERNAME:PASSWORD@HOST:5432/postgres
```

Replace the placeholders with your own database connection details.
URL-encode special characters in the database password when necessary.

The application loads the connection string using Python-dotenv.

The `.env` file is excluded from version control through `.gitignore`.
Never commit database credentials or share them publicly.

For cloud deployment, configure `DATABASE_URL` in the Render
environment variables instead of uploading the `.env` file.

### 5. Start the FastAPI Backend

Open the first terminal:

```bash
python -m uvicorn api:app --reload --port 3125
```

Backend URL:

http://127.0.0.1:3125

Swagger API documentation:

http://127.0.0.1:3125/docs

### 6. Start the Streamlit Frontend

Open a second terminal and activate the same virtual environment.

```bash
python -m streamlit run frontend.py --server.port 8501
```

Application URL:

http://localhost:8501

Both servers must remain running while using the application.

The PostgreSQL database tables are initialized automatically
when the backend starts.

Existing database records are preserved across application
restarts and redeployments.

## Application Screenshots

### 1. Store Dashboard

A centralized dashboard displaying daily sales, customer traffic,
conversion rates, employee productivity metrics, and sales goal
achievement.

![Store Dashboard](screenshots/dashboard_1.png)

Hourly sales visualization for monitoring sales performance
throughout the day.

![Hourly Sales Performance](screenshots/dashboard_2.png)

---

### 2. Sales and Transactions

An interactive transaction management interface supporting product
entry, shopping cart management, discounts, tax calculations,
and receipt generation.

![Sales and Transactions](screenshots/transactions_1.png)

Transaction history with search and filtering capabilities.

![Transaction History](screenshots/transactions_2.png)

---

### 3. Customer Traffic and Conversion

Hourly customer traffic monitoring and conversion analysis
to evaluate store performance and customer engagement.

![Customer Traffic and Conversion](screenshots/customer_traffic.png)

---

### 4. Employee Performance

Individual employee performance monitoring, sales goal tracking,
and productivity analysis.

![Employee Performance](screenshots/employee_performance_1.png)

Employee leaderboard for comparing individual sales performance
and goal achievement.

![Employee Leaderboard](screenshots/employee_performance_2.png)

---

### 5. Store Sales Goals

Daily sales goal management, achievement tracking, and historical
store performance analysis.

![Store Sales Goals](screenshots/store_goals.png)

---

### 6. Reports and Analytics

Business performance reporting with sales summaries, key performance
indicators, historical analysis, and downloadable reports.

![Reports and Analytics](screenshots/reports.png)

---

### 7. AI Business Assistant

A rule-based business intelligence assistant that analyzes retail
performance metrics and provides actionable recommendations
to support store management.

![AI Business Assistant](screenshots/ai_assistant.png)


## Testing

The project includes test scripts for database operations,
retail performance calculations, and customer traffic tracking.

API endpoints and frontend modules were manually exercised during
development using Swagger UI and the Streamlit application.

### Database Testing

- PostgreSQL connection verification
- Database table initialization
- Employee registration and duplicate prevention
- Employee sales goal creation and updates
- Transaction and transaction item storage
- Customer traffic recording and updates
- Store sales goal management
- Foreign key relationship verification

### Application Testing

- REST API endpoint testing
- Input validation and error handling
- All seven frontend modules
- Retail performance metric calculations
- Local and cloud application integration

### Cloud Deployment Testing

- Render backend deployment verification
- Supabase PostgreSQL connectivity
- Streamlit frontend integration
- Database record retrieval and storage
- Data persistence verification after backend restart

Existing database records were successfully retrieved after
restarting the deployed backend.



## Future Improvements

- User authentication and role-based access control
- Product inventory management
- Barcode scanning integration
- Database query optimization and connection pooling
- Advanced business forecasting
- Machine learning-based sales predictions
- Mobile-friendly interface improvements

## Skills Demonstrated

- Full-stack software development
- Python programming
- REST API design
- SQL and relational database management
- Data analytics and visualization
- Object and data modeling
- Input validation and error handling
- Software debugging
- Version control
- Business problem-solving
- User interface development

## Author

**Bansil Bhanderi**

Computer Engineering Student

Paul G. Allen School of Computer Science & Engineering

University of Washington, Seattle

This project combines my retail management experience with my
interest in software engineering, data analytics, and developing
technology solutions for realworld business problems.