# SmartShop agent instructions

These instructions apply to SmartShop and its hosted storefront.

## Choose the implementation

- For the Python app, edit `app.py`, `templates/`, or `static/`. Install `requirements.txt` in a virtual environment and run `python app.py` from the SmartShop directory.
- For the live storefront, edit `hosted/worker/index.js`. The Worker has its own routes, catalog and styles, and uses D1 for persistence. For a change requested across both storefronts, update and test both implementations.

## Verify the shopping flow

1. Use a temporary database and a demo account. For Flask, set `SHOP_DB` to a temporary SQLite path and set a temporary `SECRET_KEY` before importing the app.
2. Search for a product, add it to the cart and change the quantity. Calculate totals in integer paise and check the displayed rupee amount.
3. Register and sign in. Verify the cart survives login. Place a demo order and confirm its items, quantities and total in the shopper's order history. Check that the cart is empty after checkout.
4. For a Worker change, run `bash scripts/build.sh` and `node scripts/validate-artifact.mjs` from `hosted/`. Exercise the affected routes separately. Send the session cookie and a matching Origin when testing form submissions.

Keep local databases, session secrets and credentials out of commits. When asked to publish, use the existing private Site identified in `hosted/.openai/hosting.json` and verify the deployment before sharing its URL.
