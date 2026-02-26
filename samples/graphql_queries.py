"""Run GraphQL queries and mutations against the Vanilla API.

Usage:
    python samples/graphql_queries.py

Demonstrates listEnvelopes, getEnvelope (with nested recipients), and createEnvelope.
"""

import json
import sys
import requests
from config import API_URL, ACCOUNT_ID
from auth import auth_headers

GRAPHQL_URL = f"{API_URL}/api/graphql"


def run_query(headers, query, variables=None):
    """Execute a GraphQL query/mutation and return the response data."""
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    resp = requests.post(GRAPHQL_URL, json=payload, headers=headers)
    resp.raise_for_status()
    body = resp.json()
    if "errors" in body:
        for err in body["errors"]:
            print(f"  GraphQL error: {err['message']}", file=sys.stderr)
    return body.get("data")


def list_envelopes(headers):
    query = """
    query ListEnvelopes($accountId: ID!) {
      envelopes(accountId: $accountId, first: 5) {
        edges {
          node {
            id
            title
            state
            createdAt
          }
        }
      }
    }
    """
    data = run_query(headers, query, {"accountId": ACCOUNT_ID})
    if not data:
        return []
    edges = data.get("envelopes", {}).get("edges", [])
    print(f"Listed {len(edges)} envelope(s):")
    for edge in edges:
        node = edge["node"]
        print(f"  {node['id']}: {node.get('title', 'Untitled')} [{node['state']}]")
    return edges


def get_envelope_with_recipients(headers, envelope_id):
    query = """
    query GetEnvelope($id: ID!) {
      envelope(id: $id) {
        id
        title
        state
        recipients {
          id
          name
          email
          role
          status
        }
      }
    }
    """
    data = run_query(headers, query, {"id": envelope_id})
    if not data:
        return None
    envelope = data["envelope"]
    print(f"\nEnvelope {envelope['id']}: {envelope.get('title')} [{envelope['state']}]")
    for r in envelope.get("recipients", []):
        print(f"  Recipient: {r['name']} <{r['email']}> — {r['role']} ({r.get('status', 'pending')})")
    return envelope


def create_envelope_mutation(headers):
    mutation = """
    mutation CreateEnvelope($input: CreateEnvelopeInput!) {
      createEnvelope(input: $input) {
        id
        title
        state
      }
    }
    """
    variables = {
        "input": {
            "accountId": ACCOUNT_ID,
            "title": "GraphQL-Created Envelope",
            "message": "Created via the GraphQL API.",
        }
    }
    data = run_query(headers, mutation, variables)
    if not data:
        return None
    envelope = data["createEnvelope"]
    print(f"\nCreated envelope via mutation: {envelope['id']} [{envelope['state']}]")
    return envelope


def main():
    try:
        headers = auth_headers()

        print("=== List Envelopes ===")
        edges = list_envelopes(headers)

        if edges:
            first_id = edges[0]["node"]["id"]
            print(f"\n=== Get Envelope with Recipients ({first_id}) ===")
            get_envelope_with_recipients(headers, first_id)

        print("\n=== Create Envelope Mutation ===")
        create_envelope_mutation(headers)

        print("\nDone!")
    except requests.HTTPError as exc:
        print(f"HTTP error: {exc.response.status_code} — {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
