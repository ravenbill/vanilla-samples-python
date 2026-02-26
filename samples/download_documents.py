"""Download the signed PDF and certificate of completion for a completed envelope.

Usage:
    ENVELOPE_ID=env_xxx python samples/download_documents.py

Saves files to the current directory.
"""

import os
import sys
import requests
from config import API_URL
from auth import auth_headers


def get_envelope(headers, envelope_id):
    resp = requests.get(f"{API_URL}/api/envelopes/{envelope_id}", headers=headers)
    resp.raise_for_status()
    return resp.json()


def download_document(headers, envelope_id, document_id, filename):
    """Download a single document and write it to disk."""
    resp = requests.get(
        f"{API_URL}/api/envelopes/{envelope_id}/documents/{document_id}/download",
        headers=headers,
        stream=True,
    )
    resp.raise_for_status()
    with open(filename, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    size_kb = os.path.getsize(filename) / 1024
    print(f"  Saved {filename} ({size_kb:.1f} KB)")


def download_certificate(headers, envelope_id, filename):
    """Download the certificate of completion."""
    resp = requests.get(
        f"{API_URL}/api/envelopes/{envelope_id}/certificate",
        headers=headers,
        stream=True,
    )
    resp.raise_for_status()
    with open(filename, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    size_kb = os.path.getsize(filename) / 1024
    print(f"  Saved {filename} ({size_kb:.1f} KB)")


def main():
    envelope_id = os.getenv("ENVELOPE_ID")
    if not envelope_id:
        print("Set ENVELOPE_ID to the envelope you want to download.", file=sys.stderr)
        sys.exit(1)

    try:
        headers = auth_headers()
        envelope = get_envelope(headers, envelope_id)
        state = envelope.get("state")
        print(f"Envelope {envelope_id} — state: {state}")

        if state != "completed":
            print("Warning: envelope is not yet completed; downloads may not be available.")

        documents = envelope.get("documents", [])
        if not documents:
            print("No documents found on this envelope.")
            return

        print(f"\nDownloading {len(documents)} document(s)...")
        for doc in documents:
            filename = f"{envelope_id}_{doc.get('name', doc['id'])}"
            if not filename.endswith(".pdf"):
                filename += ".pdf"
            download_document(headers, envelope_id, doc["id"], filename)

        print("\nDownloading certificate of completion...")
        download_certificate(headers, envelope_id, f"{envelope_id}_certificate.pdf")

        print("\nDone!")
    except requests.HTTPError as exc:
        print(f"HTTP error: {exc.response.status_code} — {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
