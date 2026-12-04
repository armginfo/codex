# SmartShop
A local learning project using Flask, SQLite, Jinja HTML, CSS and optional Bootstrap CDN styling. Python 3.10+ recommended.

## Run
Open a terminal in this folder:
```
python -m venv .venv
```
Activate on Windows PowerShell: `.venv\Scripts\Activate.ps1`
On macOS/Linux: `source .venv/bin/activate`
```
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. Database and local session secret are created automatically.

## Admin
Stop the server or use another terminal with the virtual environment active:
```
python -m flask --app app create-admin
```
Enter your own email and password, then log in on the website and open Admin.

## Notes
Prices are sample Indian rupee amounts stored as integer paise. Product visuals are emojis, not photos. Checkout is simulated; no real payment, shipping, inventory tracking or email delivery. This is a learning demo, not production-ready: add rate limits, HTTPS, production hosting, stronger validation, backups and payment integration before real use. Do not commit shop.db or .secret. Bootstrap uses a CDN; local CSS remains available offline.
