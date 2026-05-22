# 🚀 VeggieShop — Run Guide

How to **start, use, and stop** the app day-to-day. Assumes you've already done `SETUP.md` once.

---

## ▶️ Start the app (every time)

Open PowerShell and run these **three commands**:

```powershell
cd C:\VeggieShop
venv\Scripts\Activate.ps1
python run.py
```

Your prompt should now show `(venv)` and the server log should say:

```
 * Running on http://127.0.0.1:5000
 * Running on http://localhost:5000
```

Open **http://localhost:5000** in your browser. ✅

> 💡 **Tip:** Make a desktop shortcut. Create a file `start.bat` on your desktop with:
> ```bat
> @echo off
> cd /d C:\VeggieShop
> call venv\Scripts\activate.bat
> python run.py
> pause
> ```
> Double-click it to launch the app.

---

## ⏹ Stop the app

In the PowerShell window where the server is running:

- Press **`Ctrl + C`**
- Wait for the prompt to come back, then close the window if you want.

---

## 🔑 Default accounts

### Admin login
- URL: **http://localhost:5000/admin/login**
- Email: `admin@veggieshop.com`
- Password: `Admin@123`

(These come from your `.env` file. Change them there if needed, then restart the server.)

### Customer login
There are no default customer accounts.

1. Go to **http://localhost:5000/register**
2. Fill the form (email, 10-digit phone, password with uppercase + lowercase + digit, min 8 chars)
3. Log in at **/login**

---

## 🗺️ Where to click — page tour

| URL | What it does |
|-----|--------------|
| `/` | Redirects you to login or shop depending on auth state |
| `/home` | Public landing page with hero, categories, top picks |
| `/register` | Create a customer account |
| `/login` | Customer login |
| `/shop` | Main shopping dashboard — products, filters, sort, search |
| `/product/<slug>` | Product detail page |
| `/cart` | Your cart with live totals |
| `/checkout` | Address + payment selection |
| `/orders` | List of your placed orders |
| `/orders/<id>` | Invoice + delivery tracker |
| `/profile` | Edit name/phone/password |
| `/admin/login` | Admin login (separate from customer login) |
| `/admin/` | Admin dashboard with charts |
| `/admin/products` | Add / edit / hide products |
| `/admin/categories` | Manage categories |
| `/admin/orders` | All orders + status changes |
| `/admin/users` | Customer list |

---

## 🛒 Customer flow walkthrough

1. **Register** at `/register` (uppercase + lowercase + digit + min 8 chars).
2. **Login** at `/login`.
3. On the **shop dashboard**:
   - Click a category in the sidebar to filter
   - Switch between **Vegetables / Fruits** tabs
   - Use the search bar (top navbar or page) — suggestions appear instantly
   - Change sort order from the dropdown
4. On any product card:
   - Use the **− / +** stepper to set quantity (in kg)
   - Click **🛒** to add to cart, or **Buy now** to skip straight to checkout
5. Open **Cart** (top-right). Edit quantities — totals update live.
6. Click **Proceed to checkout**.
7. Enter a delivery address (or pick a saved one).
8. Choose **Cash on Delivery** or **Online (simulated)**.
9. Click **Place order** → see the success page with order number.
10. Visit **Orders** to see history. Click any order → invoice + tracker. You can also cancel before delivery.

---

## 🛠 Admin flow walkthrough

1. Logout from any customer session.
2. Go to **`/admin/login`** and sign in with admin credentials.
3. **Dashboard** shows: total users / orders / products / revenue, today's stats, 7-day sales chart, top-selling doughnut, low-stock alerts, recent orders.
4. **Products** → add new product (with image upload **or** image URL), edit price/stock/description, hide a product.
5. **Categories** → add new categories (vegetable or fruit kind).
6. **Orders** → click an order → change status (Pending → Packed → Shipped → Delivered → Cancelled). Marking COD as Delivered auto-marks payment as Paid.
7. **Customers** → search by name/email, see total orders per customer.

---

## 🌙 Dark mode

Click the moon/sun icon in the navbar (or in the admin sidebar). The choice is remembered in your browser.

---

## 🧪 Useful dev tasks

### Re-seed (add new sample data without wiping existing)
```powershell
python seed.py
```

### Reset the database (⚠ wipes everything)
```powershell
mysql -u root -p -e "DROP DATABASE veggieshop; CREATE DATABASE veggieshop CHARACTER SET utf8mb4;"
python seed.py
```

### Run on a different port
Edit `run.py`:
```python
app.run(host="0.0.0.0", port=5050, debug=True)
```

### Access from another device on your network
1. Find your PC's local IP:
   ```powershell
   ipconfig | findstr IPv4
   ```
   e.g. `192.168.1.5`
2. On another device on the same Wi-Fi, open `http://192.168.1.5:5000`.
3. Allow Python through Windows Firewall if prompted.

---

## 🐛 Troubleshooting (runtime)

### Browser says "This site can't be reached"
- The server isn't running. Re-run `python run.py`.
- Or the venv isn't active — your terminal must show `(venv)` before running.

### "Invalid email or password" at customer login
- Check Caps Lock.
- If you're trying to use the admin account on the customer login page, it'll refuse — admin must use `/admin/login`.

### "Out of stock" or product missing
- Stock was decremented by an order. Update the stock from **Admin → Products → Edit**.
- Or you hid the product. Re-tick **Active** in the edit form.

### Images show broken
- The seed file uses Unsplash URLs. If you're offline, cards show "No Image" placeholders. Either go online, or upload your own images via **Admin → Products → Edit → Upload image**.

### "MySQL server has gone away" after the machine sleeps
- The connection pool dropped. Just refresh the page — SQLAlchemy reconnects automatically (`pool_pre_ping` is enabled).

### Changes to Python code aren't reflected
- Flask's debug auto-reloader should restart on save. If not, stop the server (`Ctrl+C`) and `python run.py` again.

### Changes to CSS/JS aren't reflected
- Browser cache. Hard-reload with **Ctrl + F5**, or open DevTools (F12) → Network tab → tick "Disable cache" while DevTools is open.

---

## 📦 What gets created on disk

- `app/static/uploads/` — admin-uploaded product images
- `veggieshop` MySQL database — all data (users, products, orders)
- `__pycache__/` folders — Python bytecode, safe to delete

Backups: dump the MySQL database periodically:
```powershell
mysqldump -u root -p veggieshop > veggieshop-backup.sql
```

---

## 🆘 Quick reference card

| Action | Command |
|--------|---------|
| Start server | `cd C:\VeggieShop; venv\Scripts\Activate.ps1; python run.py` |
| Stop server | `Ctrl + C` in the server window |
| Open store | http://localhost:5000 |
| Open admin | http://localhost:5000/admin/login |
| Re-seed data | `python seed.py` |
| Install a new package | `pip install <name>` then add it to `requirements.txt` |
| Exit venv | `deactivate` |

That's it — happy shopping. 🥬🍎
