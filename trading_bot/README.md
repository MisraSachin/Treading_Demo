# Trading Bot — Binance Futures Testnet (USDT-M)

A small Python application to place **Market** and **Limit** orders on Binance Futures Testnet (USDT-M) with a clean structure, logging, and error handling.

## Setup

### 1. Binance Futures Testnet account

- Register at [Binance Futures Testnet](https://testnet.binancefuture.com/).
- Generate API key and secret in the testnet dashboard.
- Base URL used by the app: `https://testnet.binancefuture.com`

### 2. Python environment

- Python **3.10+** recommended (3.8+ should work).

```bash
cd trading_bot
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. API credentials (Futures Testnet only)

**Do not use the main Binance site (binance.com).** The "API Management" page there is for Spot/Mainnet — those keys will **not** work with this bot.

Use **Futures Testnet** only:

1. Open **https://testnet.binancefuture.com** in your browser.
2. Log in (or register with email — no real funds).
3. In the testnet site, open the **user/profile menu** (top right) and look for **API Management** or **Create API** (wording may vary). Create a new API key there and copy both the **API Key** and **Secret Key**.
4. If the testnet has **restrictions**: enable trading/Futures if shown, and either add your IP or leave IP restriction off.

Then in your project:

```bash
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Edit `.env` with the keys you created on **testnet.binancefuture.com**:

```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

Use plain values (no quotes). **Do not commit `.env` or share these keys.**

## How to run

All commands are run from the `trading_bot` directory (with venv activated).

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET -q 0.001
```

Short form (`-s` symbol, `-t` type, `-q` quantity):

```bash
python cli.py -s BTCUSDT --side BUY -t MARKET -q 0.001
```

Example (SELL):

```bash
python cli.py -s BTCUSDT --side SELL -t MARKET -q 0.001
```

### Place a LIMIT order

Use `--symbol` / `-s`, `--side`, `--type` / `-t`, `-q` / `--quantity`, and for LIMIT also `-p` / `--price`:

```bash
python cli.py -s BTCUSDT --side BUY -t LIMIT -q 0.001 -p 50000
```

```bash
python cli.py -s BTCUSDT --side SELL -t LIMIT -q 0.001 -p 52000
```

### Help

```bash
python cli.py --help
```

## Output

The CLI prints:

1. **Order request summary** — symbol, side, type, quantity, price (if LIMIT).
2. **Order response details** — `orderId`, `status`, `executedQty`, `avgPrice`, etc.
3. A short **success/failure** message.

Example:

```
--- Order request ---
  Symbol:     BTCUSDT
  Side:       BUY
  Type:       MARKET
  Quantity:   0.001
---
--- Order response ---
  orderId:        12345678
  clientOrderId:  abc123
  status:         FILLED
  origQty:        0.001
  executedQty:    0.001
  avgPrice:       97234.50
---
Success: order placed.
```

## Logging

- Logs are written to `trading_bot/logs/` with a daily file: `trading_bot_YYYY-MM-DD.log`.
- Logged: API request params (no secrets), response status and body, errors, and validation issues.
- Console output mirrors the same format.

### Understanding the log file

Each line has the form: **`date time | LEVEL | source | message`**

| Part | Meaning |
|------|--------|
| **Date & time** | When the event happened (e.g. `2026-02-04 22:42:38`) |
| **LEVEL** | `INFO` = normal step; `ERROR` = something failed |
| **source** | Which part of the bot wrote the line (`trading_bot.orders`, `trading_bot.client`, etc.) |
| **message** | What happened (e.g. "Placing order...", "Request: POST...", "Response status=401...") |

**Typical flow for one order:**
1. **INFO** `trading_bot.orders` — "Placing order: symbol=... side=... type=... quantity=..." (your order summary).
2. **INFO** `trading_bot.client` — "Request: POST ... params=..." (exact data sent to Binance).
3. **INFO** `trading_bot.client` — "Response status=... body=..." (Binance’s reply).
4. If the response is OK (status 200): no error. If status is 401 or body has an error code: you’ll see **ERROR** lines and a **Traceback** (which file and line raised the error).

**Traceback** = stack of function calls from your command (`cli.py`) down to where the error was raised (`client.py`). It does not mean your code is broken; it shows where the failure was detected (often an API error from Binance).

## Project structure

```
trading_bot/
  bot/
    __init__.py
    client.py         # Binance Futures Testnet HTTP client (signed requests)
    orders.py         # Order placement + response formatting
    validators.py     # Input validation (symbol, side, type, quantity, price)
    logging_config.py # File + console logging
  cli.py              # CLI entry point (Typer)
  logs/               # Log files (created at runtime)
  sample_logs/        # Example log snippets (MARKET + LIMIT)
  README.md
  requirements.txt
  .env.example
```

## Assumptions

- **USDT-M only** — no Coin-M futures.
- **One-way position mode** (default) — no hedge mode.
- **Limit orders** use `timeInForce=GTC` (Good-Til-Cancel).
- **Testnet only** — base URL is fixed to `https://testnet.binancefuture.com`.
- Credentials are provided via `.env` (or environment variables), not CLI flags.
- Quantity and price use string/decimal precision as required by the API.

## Error handling

- **Validation**: invalid symbol, side, type, quantity, or missing price for LIMIT → clear message and exit code 1.
- **API errors**: bad response or error code from Binance → message and exit code 1.
- **Network**: timeouts or connection errors → logged and reported, exit code 1.

## Sample logs

See `sample_logs/` for example log output from:

- `market_order.log` — one MARKET order.
- `limit_order.log` — one LIMIT order.

These were produced by running the CLI with real testnet credentials; request/response bodies are truncated where appropriate.

## Troubleshooting API errors

- **-2014 "API-key format invalid"**  
  Use API keys from **Futures Testnet** only: https://testnet.binancefuture.com (not Spot/Mainnet). In `.env` use plain values, no quotes.

- **-2015 "Invalid API-key, IP, or permissions for action"**  
  The key is accepted but not allowed to trade. On https://testnet.binancefuture.com, open your API key and:
  1. Ensure **"Enable Futures"** (or equivalent trading permission) is **ON**.
  2. If **"Restrict access to trusted IPs"** is ON, either add your current IP to the list or turn this restriction **OFF** for testnet.

## License

MIT (or as specified in your repo).
