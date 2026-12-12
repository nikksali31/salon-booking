# Nikora Unisex Salon

Django website for salon services, appointments, customer accounts, reviews and salon administration.

## Stack

- Frontend: Django HTML templates, CSS and JavaScript
- Backend: Python and Django
- SQL database: SQLite (`db.sqlite3`)
- Online checkout: Razorpay Standard Checkout (test/live keys are supplied through environment variables)

## Run on Windows PowerShell

From this folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

## Salon administration

Create the first admin account:

```powershell
python manage.py createsuperuser
```

Then open <http://127.0.0.1:8000/dashboard/> for the salon overview or <http://127.0.0.1:8000/admin/> to manage bookings, service prices, staff, coupons and reviews.

## Razorpay test checkout

Create test keys in your Razorpay account and set them in the same PowerShell window before starting Django:

```powershell
$env:RAZORPAY_KEY_ID = "rzp_test_your_key_id"
$env:RAZORPAY_KEY_SECRET = "your_test_secret"
python manage.py runserver
```

The secret stays on the server. For live payments, use your live keys and deploy over HTTPS. Cash at the salon remains available without payment credentials.

## Deploy to Render

This repository includes a Render Blueprint. In Render, create a Blueprint instance and connect `nikksali31/salon-booking`; Render will create the web service and PostgreSQL database. The Blueprint uses free plans for a trial deployment. Free web services can sleep while idle, and free PostgreSQL databases expire after 30 days. Upgrade the database before keeping real customer or booking data.

After the first deploy, create an admin user from the Render Shell with `python manage.py createsuperuser`. Add `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` in the web service's environment if you want to enable online checkout.

## Customer features

- Create an account, sign in and view booking history.
- Select a service, eligible artist, date and time.
- Pay at the salon or use configured Razorpay checkout.
- Use the seeded `WELCOME10` discount code.
- Leave one review for a completed or past appointment. Reviews appear publicly after an admin approves them.

Prices and contact details are starter content. Update them in Django admin before using the site for a real salon. Category and staff photo URLs are also editable there.
