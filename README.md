# Northstar Ecommerce — Python + MySQL

A full-stack ecommerce demo with a responsive HTML/CSS/JavaScript storefront, Python Flask backend, and MySQL database.

## Requirements
- Python 3.10+
- MySQL Server 8+ (or a compatible MySQL server)
- VS Code (optional)

## 1. Create the MySQL database

Start MySQL, then open MySQL Workbench or the MySQL command-line client and run:

```sql
CREATE DATABASE northstar_shop
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER 'shop_user'@'localhost' IDENTIFIED BY 'ChangeThisPassword!';
GRANT ALL PRIVILEGES ON northstar_shop.* TO 'shop_user'@'localhost';
FLUSH PRIVILEGES;
```

If you prefer to use your existing MySQL account, you can do that instead. Do not use the example password in a real deployment.

## 2. Install Python packages

Open this project folder in VS Code. In the terminal:

```bash
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows CMD**
```bat
.venv\Scripts\activate.bat
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

## 3. Set the database connection

The backend reads the connection string from `DATABASE_URL`.

**Windows PowerShell**
```powershell
$env:DATABASE_URL="mysql+pymysql://shop_user:ChangeThisPassword!@localhost:3306/northstar_shop"
```

**Windows CMD**
```bat
set DATABASE_URL=mysql+pymysql://shop_user:ChangeThisPassword!@localhost:3306/northstar_shop
```

**macOS / Linux**
```bash
export DATABASE_URL="mysql+pymysql://shop_user:ChangeThisPassword!@localhost:3306/northstar_shop"
```

If your MySQL password contains special characters such as `@`, `#`, `/`, or `:`, URL-encode those characters in the connection string.

## 4. Run the website

```bash
python app.py
```

Open:

http://127.0.0.1:5000

The backend creates the `products` and `orders` tables and inserts sample products the first time it starts.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/products` | List all products |
| GET | `/api/products/<id>` | Get one product |
| POST | `/api/orders` | Create an order and reduce stock |
| GET | `/api/orders/<id>` | View an order |

Example order JSON:

```json
{
  "name": "Asha Patel",
  "email": "asha@example.com",
  "address": "Ahmedabad, Gujarat",
  "items": [
    {"product_id": 1, "quantity": 2}
  ]
}
```

## Notes
- Cart contents are stored in the browser's localStorage.
- Orders and product inventory are stored in MySQL.
- This is a learning/demo project. Checkout does not collect real payments.
- Before production use, add authentication, admin authorization, CSRF protection, rate limiting, robust validation, HTTPS, secure secret management, payment-provider integration, shipping/tax rules, migrations, and production hosting.
