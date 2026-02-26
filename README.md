# Vanilla API — Python Samples

Ready-to-run Python scripts demonstrating common [Vanilla](https://vanillaforwork.com) API workflows: creating envelopes, adding recipients, downloading documents, handling webhooks, and more.

Source: <https://github.com/ravenbill/vanilla-samples-python>

## Prerequisites

- Python 3.8+
- [requests](https://pypi.org/project/requests/) (`pip install requests`)

## Feature Status

Most samples work with the current Vanilla Esign API. The following samples demonstrate **planned features** that are not yet implemented:

- `samples/use_templates.py` — Templates (planned)
- `samples/bulk_send.py` — Bulk Send (planned)

## Setup

```bash
git clone https://github.com/ravenbill/vanilla-samples-python.git
cd vanilla-samples-python
pip install -r requirements.txt
```

Set the required environment variables (or create a `.env` file and source it):

```bash
export VANILLA_API_URL="https://demo.ravenbill.com"   # or https://www.ravenbill.com for production
export VANILLA_EMAIL="you@example.com"
export VANILLA_PASSWORD="your-password"
export VANILLA_ACCOUNT_ID="acct_abc123"
```

## Running Samples

Each script in `samples/` is standalone:

```bash
python samples/create_and_send_envelope.py
python samples/add_recipients.py
python samples/use_templates.py
python samples/check_status.py
python samples/download_documents.py
python samples/webhook_handler.py          # starts a local server on port 8000
python samples/bulk_send.py                # reads data/recipients.csv
python samples/graphql_queries.py
```

## Samples Overview

| Script | Description |
|--------|-------------|
| `create_and_send_envelope.py` | Create a draft envelope, attach a document, and send it |
| `add_recipients.py` | Add user and captive recipients with signature tabs |
| `use_templates.py` | List templates and create an envelope from one |
| `check_status.py` | Poll envelope status until completion |
| `download_documents.py` | Download the signed PDF and certificate of completion |
| `webhook_handler.py` | Receive and verify webhook events via HMAC |
| `bulk_send.py` | Send envelopes to recipients listed in a CSV file |
| `graphql_queries.py` | Query and mutate envelopes using the GraphQL API |

## License

MIT — Copyright 2026 Ravenbill
