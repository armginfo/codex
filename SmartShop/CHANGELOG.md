# SmartShop changelog

## 1.2.0 — 2026-12-06

- Add simulated UPI and card payments to shopping checkout and hotel bookings in the Flask app and hosted storefront.
- Confirm orders and hotel bookings after successful demo payment and show the payment method in history.

## 1.1.0 — 2026-12-04

- Add account creation and password recovery links to the login form.
- Issue a single-use recovery code at signup and after reset. Existing users can generate a replacement by confirming their password.

## 1.0.0 — 2026-12-04

First versioned baseline for the SmartShop demo on `codex1`.

- Browse and filter products, manage a cart, register, sign in and place simulated orders.
- Review hotel and one-way flight prices, confirm simulated bookings and view booking history.
- Access both travel services directly from the category dropdown or the high-contrast booking panel.
- Run the Flask and SQLite app locally or use the private Worker and D1 storefront. The Flask edition also includes product administration.

## Release workflow

Develop changes on short-lived branches from `codex1`. Before merging, exercise the affected shopping or booking flow. For the hosted storefront, also run `bash scripts/build.sh` and `node scripts/validate-artifact.mjs` from `SmartShop/hosted/`.

Use `SmartShop/VERSION` as the application version. Update it, the hosted package version and this changelog together for each release. Increment the patch number for fixes, minor for backward-compatible features and major for breaking changes. Use the tag format `smartshop-vMAJOR.MINOR.PATCH` to distinguish SmartShop releases from other projects in this repository. Keep published tags on their original commits.
