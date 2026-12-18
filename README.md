# RubUp Helper

A Windows desktop starter app built with Python's standard Tkinter library.

## Features
- Dark desktop interface with a left navigation rail.
- Circular Score (0–100), changing every 2–3 seconds, independently of NFT prices.
- Three themes: Neon Purple, Cyber Blue, Emerald Green.
- Platform selector display set to RubUp.
- NFT market data page with a configurable JSON API endpoint.

## Run locally
Install Python 3.11+, then:
```bash
python app.py
```

## Build a Windows EXE with GitHub Actions
1. Create a new GitHub repository.
2. Upload `app.py` and the `.github/workflows/build.yml` file, preserving folders.
3. Open **Actions** → **Build RubUp Helper** → **Run workflow** (or push to `main`).
4. Download the `RubUp-Helper-Windows` artifact from the completed workflow.

## NFT price data
No reliable public Telegram collectible price API is assumed by this starter project. In **Настройки → Источник данных NFT**, enter an HTTPS endpoint that returns JSON in this format:

```json
[
  {"name":"Example collectible","price":"12 TON","change":"+2.4%","updated":"2026-12-18 12:00"}
]
```

or:
```json
{"items":[{"name":"Example collectible","price":"12 TON","change":"+2.4%","updated":"2026-12-18 12:00"}]}
```

The app displays only values returned by that endpoint; it does not fabricate market quotes. Verify the provider's reliability and terms before using it. This is a market-data display, not investment advice.
