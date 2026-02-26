"""Get an envelope by ID, list envelopes filtered by state, and poll until completed.

Usage:
    ENVELOPE_ID=env_xxx python samples/check_status.py

    If ENVELOPE_ID is not set, the script lists recent envelopes and picks the first one.
"""

import os
import sys
import time
import requests
from config import API_URL, ACCOUNT_ID
from auth import auth_headers

POLL_INTERVAL = 5  # seconds
MAX_POLLS = 24     # 2 minutes max


def get_envelope(headers, envelope_id):
    resp = requests.get(f"{API_URL}/api/envelopes/{envelope_id}", headers=headers)
    resp.raise_for_status()
    return resp.json()


def list_envelopes(headers, state=None):
    params = {"account_id": ACCOUNT_ID}
    if state:
        params["state"] = state
    resp = requests.get(f"{API_URL}/api/envelopes", params=params, headers=headers)
    resp.raise_for_status()
    return resp.json().get("data", [])


def poll_until_complete(headers, envelope_id):
    """Poll the envelope until its state is 'completed' or we time out."""
    print(f"\nPolling envelope {envelope_id} every {POLL_INTERVAL}s (max {MAX_POLLS} attempts)...")
    for attempt in range(1, MAX_POLLS + 1):
        envelope = get_envelope(headers, envelope_id)
        state = envelope.get("state", "unknown")
        print(f"  [{attempt}/{MAX_POLLS}] State: {state}")

        if state == "completed":
            print("\nEnvelope completed!")
            return envelope
        if state in ("voided", "declined", "expired"):
            print(f"\nEnvelope reached terminal state: {state}")
            return envelope

        time.sleep(POLL_INTERVAL)

    print("\nTimed out waiting for envelope to complete.")
    return None


def main():
    try:
        headers = auth_headers()
        envelope_id = os.getenv("ENVELOPE_ID")

        if envelope_id:
            envelope = get_envelope(headers, envelope_id)
            print(f"Envelope {envelope_id}: state={envelope['state']}, title={envelope.get('title')}")
        else:
            print("Listing sent envelopes...")
            envelopes = list_envelopes(headers, state="sent")
            if not envelopes:
                print("No sent envelopes found.")
                return
            for env in envelopes[:5]:
                print(f"  {env['id']}: {env.get('title', 'Untitled')} — {env['state']}")
            envelope_id = envelopes[0]["id"]

        poll_until_complete(headers, envelope_id)
    except requests.HTTPError as exc:
        print(f"HTTP error: {exc.response.status_code} — {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
