"""Create an envelope, add a user recipient and a captive recipient, then add signature tabs.

Usage:
    python samples/add_recipients.py
"""

import sys
import requests
from config import API_URL, ACCOUNT_ID
from auth import auth_headers


def create_envelope(headers):
    payload = {
        "account_id": ACCOUNT_ID,
        "title": "Recipient Demo Envelope",
    }
    resp = requests.post(f"{API_URL}/api/envelopes", json=payload, headers=headers)
    resp.raise_for_status()
    envelope = resp.json()
    print(f"Created envelope: {envelope['id']}")
    return envelope


def add_user_recipient(headers, envelope_id):
    """Add a recipient who authenticates via their Vanilla account."""
    payload = {
        "type": "user",
        "email": "signer@example.com",
        "name": "Alex Signer",
        "role": "signer",
        "order": 1,
    }
    resp = requests.post(
        f"{API_URL}/api/envelopes/{envelope_id}/recipients",
        json=payload,
        headers=headers,
    )
    resp.raise_for_status()
    recipient = resp.json()
    print(f"Added user recipient: {recipient['id']} ({recipient['name']})")
    return recipient


def add_captive_recipient(headers, envelope_id):
    """Add a captive (embedded) recipient who signs via a generated link."""
    payload = {
        "type": "captive",
        "email": "external@partner.com",
        "name": "Jordan External",
        "role": "signer",
        "order": 2,
    }
    resp = requests.post(
        f"{API_URL}/api/envelopes/{envelope_id}/recipients",
        json=payload,
        headers=headers,
    )
    resp.raise_for_status()
    recipient = resp.json()
    print(f"Added captive recipient: {recipient['id']} ({recipient['name']})")
    return recipient


def add_signature_tab(headers, envelope_id, recipient_id, page=1, x=200, y=400):
    """Place a signature tab for the given recipient."""
    payload = {
        "type": "signature",
        "page": page,
        "x": x,
        "y": y,
        "required": True,
    }
    resp = requests.post(
        f"{API_URL}/api/envelopes/{envelope_id}/recipients/{recipient_id}/tabs",
        json=payload,
        headers=headers,
    )
    resp.raise_for_status()
    tab = resp.json()
    print(f"Added signature tab {tab['id']} for recipient {recipient_id} at ({x}, {y})")
    return tab


def main():
    try:
        headers = auth_headers()
        envelope = create_envelope(headers)
        eid = envelope["id"]

        user_recip = add_user_recipient(headers, eid)
        captive_recip = add_captive_recipient(headers, eid)

        add_signature_tab(headers, eid, user_recip["id"], page=1, x=200, y=400)
        add_signature_tab(headers, eid, captive_recip["id"], page=1, x=200, y=500)

        print(f"\nDone! Envelope {eid} has 2 recipients with signature tabs.")
    except requests.HTTPError as exc:
        print(f"HTTP error: {exc.response.status_code} — {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
