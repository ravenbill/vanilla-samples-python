"""Create a draft envelope, attach a document placeholder, and send it.

Usage:
    python samples/create_and_send_envelope.py
"""

import sys
import requests
from config import API_URL, ACCOUNT_ID
from auth import auth_headers


def create_draft_envelope(headers):
    """Create a new envelope in draft state."""
    payload = {
        "account_id": ACCOUNT_ID,
        "title": "Sample Agreement",
        "message": "Please review and sign this document.",
    }
    resp = requests.post(f"{API_URL}/api/envelopes", json=payload, headers=headers)
    resp.raise_for_status()
    envelope = resp.json()
    print(f"Created draft envelope: {envelope['id']}")
    return envelope


def add_document(headers, envelope_id):
    """Add a document to the envelope."""
    payload = {
        "name": "agreement.pdf",
        "source": "blank",
    }
    resp = requests.post(
        f"{API_URL}/api/envelopes/{envelope_id}/documents",
        json=payload,
        headers=headers,
    )
    resp.raise_for_status()
    doc = resp.json()
    print(f"Added document: {doc['id']} ({doc['name']})")
    return doc


def send_envelope(headers, envelope_id):
    """Transition the envelope from draft to sent."""
    resp = requests.put(
        f"{API_URL}/api/envelopes/{envelope_id}/send",
        headers=headers,
    )
    resp.raise_for_status()
    envelope = resp.json()
    print(f"Envelope {envelope_id} sent — state: {envelope['state']}")
    return envelope


def main():
    try:
        headers = auth_headers()
        envelope = create_draft_envelope(headers)
        add_document(headers, envelope["id"])
        send_envelope(headers, envelope["id"])
        print("\nDone! Envelope created and sent successfully.")
    except requests.HTTPError as exc:
        print(f"HTTP error: {exc.response.status_code} — {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
