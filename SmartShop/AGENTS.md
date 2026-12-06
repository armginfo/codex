# SmartShop agent instructions

These instructions apply to SmartShop and its hosted storefront.

## Choose the implementation

- For the Python app, edit `app.py`, `templates/`, or `static/`. Install `requirements.txt` in a virtual environment and run `python app.py` from the SmartShop directory.
- For the live storefront, edit `hosted/worker/index.js`. The Worker has its own routes, catalog and styles, and uses D1 for persistence. For a change requested across both storefronts, update and test both implementations.

## Verify the shopping flow

1. Use a temporary database and a demo account. For Flask, set `SHOP_DB` to a temporary SQLite path and set a temporary `SECRET_KEY` before importing the app.
2. Search for a product, add it to the cart and change the quantity. Calculate totals in integer paise and check the displayed rupee amount.
3. Register and sign in. Verify the cart survives login. Check out with simulated UPI and Card in separate runs. Confirm each order's items, quantities, total and payment method in order history, and check that checkout clears the cart.
4. Review a hotel booking, pay with simulated UPI or Card, and verify the confirmation and payment method in My bookings. For checkout and hotel bookings, verify that a missing or invalid payment method creates no confirmation and that retrying a successful submission creates no duplicate. Use demo accounts and fictional addresses for these checks. The payment forms must never collect real payment details.
5. For a Worker change, run `bash scripts/build.sh` and `node scripts/validate-artifact.mjs` from `hosted/`. Exercise the affected routes separately. Send the session cookie and a matching Origin when testing form submissions.

For a release, keep `VERSION` and `hosted/package.json` in sync and record the change in `CHANGELOG.md`.

Keep local databases, session secrets and credentials out of commits. When asked to publish, use the existing private Site identified in `hosted/.openai/hosting.json` and verify the deployment before sharing its URL.
