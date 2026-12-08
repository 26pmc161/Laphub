# LapHub

LapHub is a Django laptop storefront with catalog, accounts, cart, wishlist, and
order management features.

## Local setup

1. Create and activate a virtual environment, then install dependencies:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Set the required development settings in PowerShell:

   ```powershell
   $env:DJANGO_SECRET_KEY = py -c "import secrets; print(secrets.token_urlsafe(50))"
   $env:DJANGO_DEBUG = "true"
   ```

   For a hosted deployment, set `DJANGO_SECRET_KEY` through the hosting
   provider's secret manager, leave `DJANGO_DEBUG` unset, and set
   `DJANGO_ALLOWED_HOSTS` to a comma-separated list of hostnames.

3. Initialize the database and start the server:

   ```powershell
   py manage.py migrate
   py manage.py runserver
   ```

## Optional demo data

To create the sample users and storefront data, configure passwords first:

```powershell
$env:LAPHUB_DEMO_ADMIN_PASSWORD = "choose-a-strong-password"
$env:LAPHUB_DEMO_CUSTOMER_PASSWORD = "choose-a-strong-password"
py seed_data.py
```

The SQLite database and environment files are local-only and are not tracked by
Git.
