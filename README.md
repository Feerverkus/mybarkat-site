# mybarkat.com

Static landing site for Barkat.

- `dist/` is the published site (GitHub Pages deploys this folder).
- `scripts/update_rates.py` refreshes `dist/rates.json` (CBR RUB/INR and market AED/INR) every 3 hours via GitHub Actions.
- `build.py` + `src/` rebuild `dist/` (needs `npm i @fontsource/inter @fontsource/noto-sans-devanagari` for fonts).

No secrets, keys or customer data belong in this repository.
