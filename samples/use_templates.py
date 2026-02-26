"""List available templates and create an envelope from one.

Usage:
    python samples/use_templates.py
"""

import sys
import requests
from config import API_URL, ACCOUNT_ID
from auth import auth_headers

# NOTE: Templates feature is not yet implemented in Vanilla Esign.
# This sample demonstrates the planned API design and may change.


def list_templates(headers):
    """Fetch envelopes in the 'template' state."""
    resp = requests.get(
        f"{API_URL}/api/envelopes",
        params={"account_id": ACCOUNT_ID, "state": "template"},
        headers=headers,
    )
    resp.raise_for_status()
    templates = resp.json().get("data", [])
    print(f"Found {len(templates)} template(s):")
    for t in templates:
        print(f"  - {t['id']}: {t.get('title', 'Untitled')}")
    return templates


def create_from_template(headers, template_id):
    """Create a new envelope using an existing template as the base."""
    payload = {
        "account_id": ACCOUNT_ID,
        "template_id": template_id,
        "title": "Envelope from Template",
        "message": "Created from a template via the API.",
    }
    resp = requests.post(f"{API_URL}/api/envelopes", json=payload, headers=headers)
    resp.raise_for_status()
    envelope = resp.json()
    print(f"\nCreated envelope {envelope['id']} from template {template_id}")
    print(f"  State: {envelope['state']}")
    return envelope


def main():
    try:
        headers = auth_headers()
        templates = list_templates(headers)

        if not templates:
            print("\nNo templates found. Create a template first, then re-run.")
            return

        template_id = templates[0]["id"]
        print(f"\nUsing first template: {template_id}")
        create_from_template(headers, template_id)
        print("\nDone!")
    except requests.HTTPError as exc:
        print(f"HTTP error: {exc.response.status_code} — {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
