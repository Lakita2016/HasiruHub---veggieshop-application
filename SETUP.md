# 🛠️ VeggieShop — Setup Guide

This is the **one-time setup**. Follow it once on a new machine. After this, see `RUN.md` for daily use.

> **Time required:** ~15-20 minutes (most of it is MySQL install).
> **OS:** Tested on Windows 10/11. Adjust shell commands for macOS/Linux.

---

## ✅ Prerequisites checklist

You need **three** things installed:

| Software | Version | Download |
|----------|---------|----------|
| Python | 3.11 or newer | https://www.python.org/downloads/ |
| MySQL Community Server | 8.0+ | https://dev.mysql.com/downloads/installer/ |
| A code editor (optional) | — | VS Code: https://code.visualstudio.com/ |

> ⚠️ During **Python install**, tick **“Add python.exe to PATH”** at the bottom of the installer. Without this, `python` won't work in PowerShell.

---

## Step 1 — Install Python

1. Download Python 3.11+ from the link above.
2. Run the installer.
3. **Tick “Add python.exe to PATH”** ← important.
4. Click **Install Now**.
5. Verify in a new PowerShell window:

```powershell
python --version
pip --version
```

Both should print version numbers.

---

## Step 2 — Install MySQL

1. Download the **MySQL Installer for Windows** from the link above.
2. Choose **Developer Default** during setup.
3. When asked for a **root password**, set one you'll remember (e.g. `root123`).
   You'll use this password in step 5.
4. Finish the installer. It will start the MySQL service automatically.
5. Verify MySQL is running:

```powershell
Get-Service MySQL80
```

You should see `Status: Running`. If not:

```powershell
Start-Service MySQL80
```

---

## Step 3 — Create the database

Open MySQL Command Line Client (Start menu → search "MySQL") and enter your root password. Then run:

```sql
CREATE DATABASE veggieshop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
SHOW DATABASES;
EXIT;
```

You should see `veggieshop` in the list.

> 💡 **Alternative**: use MySQL Workbench's GUI, or run from PowerShell:
> ```powershell
> mysql -u root -p -e "CREATE DATABASE veggieshop CHARACTER SET utf8mb4;"
> ```

---

## Step 4 — Create a Python virtual environment

Open PowerShell and navigate to the project:

```powershell
cd C:\VeggieShop
python -m venv venv
```

This creates a `venv\` folder containing an isolated Python install for this project.

Activate it:

```powershell
venv\Scripts\Activate.ps1
```

Your prompt should now start with `(venv)`.

> ⚠️ **If PowerShell blocks the activation script** with a security error, run this **once** to allow it:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```
> Then re-run the activate command.

---

## Step 5 — Install Python dependencies

With the venv active:

```powershell
pip install -r requirements.txt
```

Wait ~1-2 minutes. You should see “Successfully installed Flask-3.0.0 …” at the end.

---

## Step 6 — Configure environment variables

```powershell
copy .env.example .env
notepad .env
```

Notepad opens `.env`. **Edit these lines:**

```env
SECRET_KEY=replace-this-with-a-long-random-string

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_root_password   ← put your real password here
MYSQL_DB=veggieshop

ADMIN_EMAIL=admin@veggieshop.com
ADMIN_PASSWORD=Admin@123
```

Save and close Notepad.

> 🔐 **Tips:**
> - `SECRET_KEY` should be at least 32 random characters. You can generate one with:
>   ```powershell
>   python -c "import secrets; print(secrets.token_hex(32))"
>   ```
> - `ADMIN_EMAIL` / `ADMIN_PASSWORD` are the admin credentials that will be created on first run. Change them before any real deployment.

---

## Step 7 — Seed sample data

This creates the categories, ~28 sample products, and the default admin account.

```powershell
python seed.py
```

Expected output:

```
Admin created: admin@veggieshop.com
Seeded 6 categories, 28 products.
```

> 🔁 You can re-run `seed.py` safely — it skips items that already exist.

---

## Step 8 — First run

```powershell
python run.py
```

You should see:

```
 * Running on http://0.0.0.0:5000
 * Restarting with stat
```

Open **http://localhost:5000** in your browser. 🎉

---

## ✅ Setup complete

Setup is now done. From here on you only need `RUN.md`.

Press `Ctrl+C` in the PowerShell window to stop the server.

---

## 🩹 Common setup errors

### `'python' is not recognized…`
Python wasn't added to PATH. Reinstall Python and tick "Add to PATH", or add `C:\Users\<you>\AppData\Local\Programs\Python\Python311\` to your PATH manually.

### `pip` install fails on `cryptography` or `bcrypt`
You may need Microsoft Visual C++ Build Tools:
https://visualstudio.microsoft.com/visual-cpp-build-tools/

### MySQL error `(2003)` — “Can't connect”
The MySQL service isn't running. Start it:
```powershell
Start-Service MySQL80
```

### MySQL error `(1045)` — “Access denied for user 'root'”
Your `MYSQL_PASSWORD` in `.env` doesn't match your actual MySQL root password. Re-edit `.env`.

### MySQL error `(1049)` — “Unknown database 'veggieshop'”
Repeat **Step 3** — the database wasn't created.

### `ModuleNotFoundError: No module named 'flask'`
The venv isn't active. Run:
```powershell
venv\Scripts\Activate.ps1
```
…and confirm your prompt starts with `(venv)`.

### `Set-ExecutionPolicy` permission denied
Run PowerShell **as Administrator** for that one command, then close it and use a normal PowerShell window from then on.

### Port 5000 already in use
Another app is using it. Either stop that app, or change the port in `run.py`:
```python
app.run(host="0.0.0.0", port=5050, debug=True)
```
