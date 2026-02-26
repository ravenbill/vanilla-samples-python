"""Simple webhook receiver that validates HMAC signatures and logs payloads.

Usage:
    WEBHOOK_SECRET=whsec_xxx python samples/webhook_handler.py

Starts an HTTP server on port 8000 (override with PORT env var).
"""

import hashlib
import hmac
import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
PORT = int(os.getenv("PORT", "8000"))


def verify_signature(payload_bytes, signature):
    """Verify the HMAC-SHA256 signature sent by Vanilla."""
    if not WEBHOOK_SECRET:
        print("  Warning: WEBHOOK_SECRET not set — skipping verification")
        return True
    expected = hmac.new(
        WEBHOOK_SECRET.encode(), payload_bytes, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


class WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        payload_bytes = self.rfile.read(content_length)
        signature = self.headers.get("X-Vanilla-Signature", "")

        if not verify_signature(payload_bytes, signature):
            print("  REJECTED — invalid signature")
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b"Invalid signature")
            return

        try:
            event = json.loads(payload_bytes)
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Invalid JSON")
            return

        event_type = event.get("type", "unknown")
        print(f"\n  Received event: {event_type}")
        print(f"  Envelope: {event.get('envelope_id', 'N/A')}")
        print(f"  Payload:  {json.dumps(event, indent=2)[:500]}")

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass  # suppress default access logs


def main():
    if not WEBHOOK_SECRET:
        print("Tip: set WEBHOOK_SECRET to enable HMAC signature verification.\n")

    server = HTTPServer(("0.0.0.0", PORT), WebhookHandler)
    print(f"Webhook server listening on http://0.0.0.0:{PORT}")
    print("Press Ctrl+C to stop.\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
