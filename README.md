\# BizFlow ERP — Integrated Business Management System



A full-stack Enterprise Resource Planning (ERP) web application developed using Python and Django to manage business operations through a centralized platform.



\## Overview



BizFlow ERP integrates Human Resource Management, Inventory Management, Warehouse Operations, Customer Management, Sales Orders, and Invoice Generation.



The system includes authentication and role-based access control to provide secure access to different modules.



\## Features



\### 1. Human Resource Management

\- Employee directory

\- Add, edit, and view employee records

\- Department and designation management

\- Employee search



\### 2. Inventory Management

\- Product and category management

\- Warehouse management

\- Stock-in and stock-out tracking

\- Warehouse-wise stock balance

\- Low-stock monitoring

\- Stock availability validation



\### 3. Sales Management

\- Customer management

\- Sales order creation and management

\- Order confirmation and shipping

\- Warehouse assignment

\- Invoice generation and management



\### 4. Authentication and Access Control

\- User authentication and logout

\- Custom Django user model

\- Role-based access control

\- Admin, HR, Inventory Staff, Sales Staff, and Management roles



\## Technology Stack



| Component | Technology |

|---|---|

| Backend | Python, Django 5.2.18 |

| Frontend | HTML, CSS, Bootstrap |

| Database | PostgreSQL 17 |

| Database Adapter | Psycopg 3.3.6 |

| Environment Configuration | python-dotenv 1.2.4 |

| Version Control | Git and GitHub |



\## Project Structure



\- `accounts/` — Authentication and user management

\- `config/` — Django project configuration

\- `hr\_management/` — Employee management

\- `inventory/` — Products, warehouses, and stock

\- `sales/` — Customers, orders, and invoices

\- `templates/` — HTML templates

\- `manage.py` — Django management utility



\## Installation and Setup



\### Prerequisites

\- Python 3.10 or later

\- PostgreSQL

\- Git



\### 1. Clone the repository



```bash

git clone https://github.com/Anjalicode22/bizflow-erp.git

cd bizflow-erp

```



\### 2. Create a virtual environment



```powershell

python -m venv venv

.\\venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```powershell

pip install -r requirements.txt

```



\### 4. Create PostgreSQL database



Create a PostgreSQL database named `bizflow\_erp` if it does not already exist.



\### 5. Configure environment variables



Create a `.env` file in the project root using `.env.example` as a reference.



Configure:

\- `DJANGO\_SECRET\_KEY`

\- `DB\_NAME`

\- `DB\_USER`

\- `DB\_PASSWORD`

\- `DB\_HOST`

\- `DB\_PORT`



Never upload your actual `.env` file to GitHub.



\### 6. Apply database migrations



```powershell

python manage.py migrate

```



\### 7. Set up application roles



```powershell

python manage.py setup\_roles

```



\### 8. Create administrator account



```powershell

python manage.py createsuperuser

```



\### 9. Run the development server



```powershell

python manage.py runserver

```



Open http://127.0.0.1:8000/ in your browser.



\## Testing



Run automated tests:



```powershell

python manage.py test

```



Check Django configuration:



```powershell

python manage.py check

```



Check for pending migrations:



```powershell

python manage.py makemigrations --check --dry-run

```



\## Security



\- Secret keys and database credentials are stored in environment variables.

\- The `.env` file is excluded from Git.

\- Role-based permissions restrict access to application modules.

\- Never publish passwords or production credentials.



\## Project Status



Core HR, Inventory, Sales, Authentication, and Role-Based Access Control workflows have been implemented and tested.



\## Author



Developed as a full-stack Python Django ERP project.

