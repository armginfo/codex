---
name: maintain-smartshop
description: Run, explain, extend, debug, test, review, document, and release the SmartShop e-commerce demo. Use for work on the Python Flask and SQLite app, the hosted Worker and D1 storefront, or both. Includes a standalone checkout smoke test.
---

# SmartShop Maintainer

Start with the user's requested outcome and work on the relevant implementation. Use the current checkout, README, AGENTS.md and source as the authority. In armginfo/codex the app lives under SmartShop on branch codex1. An extracted ZIP may contain only the Flask app.

| Request | Where to work | What to deliver |
| --- | --- | --- |
| Run or demonstrate | Flask for local execution, existing private Site for a live link | Start the app, request the catalog, and give an address reachable by the intended user. Identify a session-local address explicitly. |
| Explain or document | Actual route, template, storage and entry point | Trace one concrete user action from form submission to response. Verify example commands and label simulated checkout. |
| Add a feature or change the UI | Flask templates/static and/or hosted/worker/index.js | Follow the affected route through display, validation and storage. Test the normal path and one relevant edge case. |
| Diagnose and repair | Implementation and environment where the failure occurs | Reproduce the symptom, isolate the failing step, make the smallest fix, then repeat the original action. |
| Test | Isolated Flask database or disposable Worker database | Report the implementation, actions exercised, observed results and any untested paths. |
| Review | Requested diff and its callers | Lead with actionable findings. Cite files and explain the user-visible consequence. Say when checks were limited to source inspection. |
| Deliver or deploy | Requested branch or existing Site | Verify the resulting branch commit or successful deployment and link directly to it. |

## Run and locate the code

From the directory containing app.py, create a Python virtual environment, install requirements.txt and launch the Flask server:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Use app.py for Flask routes, sessions and SQLite operations, templates/ for forms and static/ for local CSS. Use the Flask create-admin command documented in README.md when admin testing is requested. The hosted storefront implements its own catalog, styles, account handling and routes in hosted/worker/index.js and uses the DB binding for D1. Verify feature availability in each implementation before promising parity.

## Change, debug and review

- Trace the same product ID through catalog, product details, cart, checkout and order history. For pricing changes, calculate in integer paise and format rupees at display time. Preserve the purchase-time price and quantity in order history.
- For a cart or login issue, record the cart and session state before and after sign-in. In Flask tests, obtain the CSRF token from the rendered form. In Worker tests, retain the session cookie and send the matching Origin on form submissions.
- For checkout changes, verify empty-cart handling, quantity updates, signed-in ownership, the stored total and cart clearing. For authorization changes, use separate test accounts and verify that each sees only its own orders.
- For UI work, inspect the affected page at narrow and desktop widths and exercise its controls. For database changes, cover existing records as well as a clean installation.
- For documentation or training, give the exact working directory, command, expected result and a quick check. Use fake addresses and disposable accounts in examples.

## Run the Flask checkout smoke test

Run the following block from the directory containing app.py with the Flask virtual environment active. It creates a temporary SQLite database and session secret, exercises the real Flask routes, and removes its test data on exit. A passing result covers the customer checkout flow. Add focused checks for admin, UI, hosted behavior or feature-specific changes.

```sh
python - . <<'PY'
"""Run with the Flask app's Python interpreter and the path containing app.py."""
import importlib.util
import os
from pathlib import Path
import re
import secrets
import sys
from tempfile import TemporaryDirectory


def check(directory):
    os.environ["SHOP_DB"] = str(Path(directory) / "test.db")
    os.environ["SECRET_KEY"] = secrets.token_hex(32)
    source = Path(sys.argv[1]).resolve() / "app.py"
    spec = importlib.util.spec_from_file_location("smartshop_test_app", source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    app = module.app
    app.testing = True
    client = app.test_client()

    def page(path, expected):
        response = client.get(path)
        assert response.status_code == 200 and expected in response.get_data(as_text=True), path
        return response.get_data(as_text=True)

    def submit(path, html, **data):
        token = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        response = client.post(path, data=dict(data, csrf=token), follow_redirects=True)
        assert response.status_code == 200, path
        return response.get_data(as_text=True)

    with app.app_context():
        product = module.db().execute("SELECT id,price,name FROM products ORDER BY id LIMIT 1").fetchone()
        pid, price, name = product
        total = module.money(price * 2)
    html = submit(f"/cart/add/{pid}", page("/", "SmartShop"))
    html = submit(f"/cart/update/{pid}", html, quantity="2")
    assert total in html
    account = dict(email="shopper@example.test", password=secrets.token_urlsafe(18))
    submit("/register", page("/register", "Register"), **account)
    submit("/login", page("/login", "Login"), **account)
    html = submit("/checkout", page("/checkout", total), address="Demo address")
    assert name in html and total in html
    page("/orders", total)
    page("/cart", "Your cart is empty.")
    print("Passed registration, cart retention, quantity, checkout, order history and cart clearing.")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        check(directory)
PY
```

## Verify and publish the hosted storefront

From hosted/, run the build and module validator:

```sh
bash scripts/build.sh
node scripts/validate-artifact.mjs
```

The validator checks the deployment artifact. Exercise changed routes separately against a disposable D1-compatible database. For a checkout change, add an item, change quantity, register and log in, place a demo order, inspect its total, and verify the cleared cart.

For a GitHub delivery, target the requested branch, inspect the diff, exclude generated databases, credentials and session secrets, and verify the remote commit. For a live release, use the existing Site project in hosted/.openai/hosting.json, preserve its configured audience, and wait for successful deployment. Report local tests, hosted tests and deployment status separately.

## Example requests

- “Run SmartShop and show me how to test my first order.”
- “Add a category filter to both storefronts and check the empty-result state.”
- “Find why my cart disappears after login and test the fix.”
- “Review the checkout changes on codex1.”
- “Write a beginner lab for registering, ordering and viewing order history.”
- “Deploy the hosted storefront privately and give me the live link.”
