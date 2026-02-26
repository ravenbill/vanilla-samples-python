import requests
from config import API_URL, EMAIL, PASSWORD


def get_token():
    resp = requests.post(
        f"{API_URL}/api/auth/sign-in",
        json={"email": EMAIL, "password": PASSWORD},
    )
    resp.raise_for_status()
    return resp.json()["token"]


def auth_headers():
    return {
        "Authorization": f"Bearer {get_token()}",
        "Content-Type": "application/json",
    }
