# MediHome – Online Pharmacy Management System

## Run it
1. Start MySQL (XAMPP / MySQL Server). Create nothing by hand – the app creates the database `medihome2`.
2. Double-click `SETUP_MEDIHOME.bat` once (installs packages, creates `.env`), then `RUN_MEDIHOME.bat`.
   (Or: `pip install -r requirements.txt` then `python app.py`)
3. Open http://localhost:5000

**Accounts (created automatically)**
| Role | Email | Password |
|---|---|---|
| Admin | admin@medihome.com | Admin@12345 |
| Customer | customer@medihome.com | Customer@123 |

## What changed in this version
- **Signup**: 2-step email verification removed. Account is active immediately and you are logged in.
- **New modern UI** for every customer page (home, medicines, details, cart, checkout, confirmation, dashboard, prescriptions, login/signup, about/services/contact) – shared `templates/base.html` + `static/css/mh.css`. Light/dark mode, mobile friendly.
- **Medicine presentation**: clean product artwork is generated automatically for every medicine (`product_art.py`); real photos are kept. Right dosage form per product, search by name/company/ingredient, category, company, stock, prescription filters, sorting.
- **Payments**: Cash on Delivery, bKash, Nagad. For bKash/Nagad the customer sends money to your number (set in `.env`), then enters their number + TrxID. Duplicate TrxIDs are blocked. Admin → *Payments* verifies or rejects.
  *This is manual TrxID verification, not the live bKash/Nagad API (that needs merchant credentials from them).*
- **Prescriptions**: Rx medicines cannot be ordered without a prescription (photo/PDF upload at checkout, or reuse an earlier one). Files are checked, stored privately (not in the public static folder) and only visible to the owner and admin. Admin → *Prescriptions* approves/rejects (rejecting cancels the pending order and returns stock).
- **Promo codes**: WELCOME10, MEDI15, FLAT50, FLAT150, FREESHIP, BKASH10, NAGAD10, EID25 (dates auto-renew). Rules: minimum order, max discount, payment-method-only, first-order-only, once per customer. Admin → *Promo codes* to create/disable/delete.
- **Orders**: one summary per checkout (subtotal, 5% VAT, delivery by district & speed, discount, total), live price quote, stock reserved safely, customer can cancel Pending orders, invoice shows real totals.
- **Fixes**: password change now hashes the password, order re-order checks ownership, `/medicines/<category>` works, cart and checkout use the same VAT, Bangla text supported (utf8mb4), SameSite cookies, debug mode off by default.

## Folder notes
- `app.py` – all routes & database setup (tables are created/upgraded automatically on start)
- `product_art.py` – product image generator
- `private/prescriptions/` – uploaded prescriptions (never commit/share this folder)
