"""Read recipients from a CSV file and create+send an envelope for each.

Usage:
    python samples/bulk_send.py

Reads data/recipients.csv by default (override with CSV_PATH env var).
"""

import csv
import os
import sys
import requests
from config import API_URL, ACCOUNT_ID
from auth import auth_headers

# NOTE: Bulk Send feature is not yet implemented in Vanilla Esign.
# This sample demonstrates the planned API design and may change.

CSV_PATH = os.getenv("CSV_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "recipients.csv"))


def create_and_send_for_recipient(headers, name, email, role):
    """Create a draft envelope, add the recipient, and send it."""
    envelope_payload = {
        "account_id": ACCOUNT_ID,
        "title": f"Agreement for {name}",
        "message": f"Hi {name}, please sign this document.",
    }
    resp = requests.post(f"{API_URL}/api/envelopes", json=envelope_payload, headers=headers)
    resp.raise_for_status()
    envelope = resp.json()
    eid = envelope["id"]

    recipient_payload = {
        "email": email,
        "name": name,
        "role": role,
        "order": 1,
    }
    resp = requests.post(
        f"{API_URL}/api/envelopes/{eid}/recipients",
        json=recipient_payload,
        headers=headers,
    )
    resp.raise_for_status()

    resp = requests.put(f"{API_URL}/api/envelopes/{eid}/send", headers=headers)
    resp.raise_for_status()

    return eid


def main():
    csv_path = os.path.normpath(CSV_PATH)
    if not os.path.isfile(csv_path):
        print(f"CSV file not found: {csv_path}", file=sys.stderr)
        sys.exit(1)

    try:
        headers = auth_headers()
        sent = 0
        errors = 0

        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row["name"].strip()
                email = row["email"].strip()
                role = row.get("role", "signer").strip()

                try:
                    eid = create_and_send_for_recipient(headers, name, email, role)
                    print(f"  ✓ Sent {eid} → {name} <{email}> ({role})")
                    sent += 1
                except requests.HTTPError as exc:
                    print(f"  ✗ Failed for {email}: {exc.response.status_code}", file=sys.stderr)
                    errors += 1

        print(f"\nBulk send complete: {sent} sent, {errors} failed.")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
