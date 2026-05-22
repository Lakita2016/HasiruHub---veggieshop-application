# VeggieShop 🥬🍓

A fully-responsive online grocery platform (like BigBasket / Blinkit) for **vegetables and fruits**, built with:

- **Backend**: Flask (Python) + SQLAlchemy
- **Database**: MySQL
- **Frontend**: HTML5, CSS3 (glassmorphism + dark/light mode), vanilla JavaScript
- **Charts**: Chart.js
- **Auth**: bcrypt password hashing + Flask-Login sessions

It includes a customer storefront (browse, cart, checkout, orders, profile) and a full **admin panel** (products/categories CRUD, order management, customers, analytics dashboard with charts, low-stock alerts).

---

## Features

### Customer
- Registration & login with strong-password validation
- Profile management (name, phone, change password)
- Shop dashboard with category filters, sort, and instant search
- Product cards with rating, stock badges, price/kg
- Quantity stepper (+/-), Add to Cart, Buy Now
- Cart with live subtotal / delivery / grand total
- Free delivery over ₹500
- Checkout with saved addresses + new address form
- Payment: **Cash on Delivery** or **Online (simulated)**
- Orders page with delivery status tracker and printable invoice
- Order cancellation

### Admin
- Separate admin login
- Dashboard: total users / orders / products / revenue, today's stats, low-stock alerts, recent orders, top sellers
- Sales chart (last 7 days) and top-products doughnut chart (Chart.js)
- Products CRUD with image upload **or** image URL
- Category management
- Order management with **Pending → Packed → Shipped → Delivered** status flow
- Customer list with order counts

### UI/UX
- Glassmorphism cards, smooth hover effects
- **Dark / light mode** with persistence
- Sticky glass navbar, sidebar dashboard
- Fully responsive (mobile-first)
- Loading spinner, animated banners, page transitions

---

## Project structure

```
VeggieShop/
├── run.py                 # Entry point — `python run.py`
├── config.py              # All settings (read from .env)
├── seed.py                # Sample categories + products + default admin
├── requirements.txt
├── .env.example           # Copy to .env and fill in
├── database/
│   └── schema.sql         # Documents the schema (tables auto-created at runtime)
└── app/
    ├── __init__.py        # Flask app factory + global context
    ├── models/            # SQLAlchemy models
    │   ├── user.py
    │   ├── product.py
    │   ├── cart.py
    │   └── order.py
    ├── routes/            # Blueprints
    │   ├── auth.py        # /register /login /logout /profile
    │   ├── shop.py        # /home /shop /product/<slug>
    │   ├── cart.py        # /cart + JSON cart API
    │   ├── orders.py      # /checkout /orders /orders/<id>
    │   ├── admin.py       # /admin/* — entire admin panel
    │   └── api.py         # /api/search etc.
    ├── utils/             # decorators, helpers, validators
    ├── templates/         # Jinja templates
    │   ├── base.html
    │   ├── auth/  shop/  cart/  orders/  admin/
    └── static/
        ├── css/  js/  uploads/
```

---

## Setup (Windows)

### 1. Install Python 3.11+ and MySQL

- Python: https://www.python.org/downloads/ (tick *Add to PATH*)
- MySQL Community Server: https://dev.mysql.com/downloads/installer/

During MySQL setup, remember the **root password** you set.

### 2. Create the database

Open MySQL Command Line Client (or MySQL Workbench) and run:

```sql
CREATE DATABASE veggieshop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Or run the provided file:

```powershell
mysql -u root -p < database\schema.sql
```

### 3. Clone / open the project, then create a virtual env

```powershell
cd C:\VeggieShop
python -m venv venv
venv\Scripts\Activate.ps1     # PowerShell
# OR: venv\Scripts\activate.bat   (cmd)
```

If PowerShell blocks the activate script:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure environment

```powershell
copy .env.example .env
notepad .env
```

Edit `.env` and set at minimum:

```
SECRET_KEY=any-long-random-string
MYSQL_PASSWORD=your_mysql_password
ADMIN_EMAIL=admin@veggieshop.com
ADMIN_PASSWORD=Admin@123
```

### 6. Seed sample data (one time)

```powershell
python seed.py
```

This creates categories (Leafy/Root/Everyday Vegetables, Seasonal/Exotic/Citrus Fruits), ~28 sample products with images, and the default admin account.

### 7. Run the app

```powershell
python run.py
```

Open: **http://localhost:5000**

---

## Default accounts

| Role     | URL                              | Email                      | Password   |
|----------|----------------------------------|----------------------------|------------|
| Admin    | `/admin/login`                   | `admin@veggieshop.com`     | `Admin@123`|
| Customer | `/register` to create your own   | —                          | —          |

(Change the admin password in `.env` before any real deployment.)

---

## Notes on payments

The "Online Payment" option is **simulated** — when chosen, the order is marked as `paid` immediately. This keeps the project runnable without signing up for a payment provider.

To plug in a real gateway later:
- **Stripe** (`pip install stripe`) — works worldwide, test mode is free
- **Razorpay** (`pip install razorpay`) — common for Indian grocery apps, test mode is free

Both providers have free sandbox/test API keys. In `app/routes/orders.py`, the line:

```python
payment_status="paid" if payment_method == "online" else "pending",
```

is the spot to replace with a real gateway call that returns a paid/failed result.

---

## Troubleshooting

**MySQL connection error (`2003`, `1045`)**
- Verify MySQL service is running (`Services.msc` → `MySQL80` → Start)
- Confirm `MYSQL_PASSWORD` in `.env` matches your root password
- Check that the `veggieshop` database exists

**ModuleNotFoundError**
- Make sure venv is active (`venv\Scripts\Activate.ps1`)
- Re-run `pip install -r requirements.txt`

**Images not loading**
- The seed file uses Unsplash URLs. If you're offline, the cards show a placeholder.
- For uploaded images, check `app/static/uploads/` is writable.

**Admin login page rejects login**
- The default admin is created on first app start (or by `python seed.py`).
- Use the credentials from your `.env` file.

---

## Customization

- **Currency / delivery threshold**: edit `config.py` (`DELIVERY_CHARGE`, `FREE_DELIVERY_THRESHOLD`).
- **Sample products**: edit `seed.py` and rerun (it skips items that already exist).
- **Theme colors**: change CSS variables at the top of `app/static/css/style.css` (`--c-primary`, `--c-secondary`, `--c-accent`).

---

Built with care · Co-Authored-By: Claude
