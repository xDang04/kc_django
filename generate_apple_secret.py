# python generate_apple_secret.py

import jwt
import datetime
import requests

# --- Apple thông tin ---
TEAM_ID = "YOUR_TEAM_ID"
CLIENT_ID = "com.example.app"  # Service ID
KEY_ID = "YOUR_KEY_ID"


# Khi bạn tạo Key cho "Sign in with Apple", Apple cho download 1 lần duy nhất file AuthKey_<KEY_ID>.p8.
with open("AuthKey_YOUR_KEY_ID.p8", "r") as f:
    PRIVATE_KEY = f.read()

# --- Keycloak thông tin ---
KEYCLOAK_URL = "http://localhost:8080"
REALM = "myrealm"
PROVIDER_ALIAS = "apple"   # alias bạn đặt khi tạo Identity Provider
ADMIN_USER = "admin"
ADMIN_PASS = "admin"

# 1. Sinh secret mới
headers = {"kid": KEY_ID, "alg": "ES256"}
claims = {
    "iss": TEAM_ID,
    "iat": datetime.datetime.utcnow(),
    "exp": datetime.datetime.utcnow() + datetime.timedelta(days=180),
    "aud": "https://appleid.apple.com",
    "sub": CLIENT_ID
}
new_secret = jwt.encode(claims, PRIVATE_KEY, algorithm="ES256", headers=headers)

# 2. Lấy access token của Keycloak Admin
token_resp = requests.post(
    f"{KEYCLOAK_URL}/realms/master/protocol/openid-connect/token",
    data={
        "client_id": "admin-cli",
        "username": ADMIN_USER,
        "password": ADMIN_PASS,
        "grant_type": "password"
    }
)
access_token = token_resp.json()["access_token"]

# 3. Update secret vào Identity Provider
update_resp = requests.put(
    f"{KEYCLOAK_URL}/admin/realms/{REALM}/identity-provider/instances/{PROVIDER_ALIAS}",
    headers={
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    },
    json={
        "config": {
            "clientId": CLIENT_ID,
            "clientSecret": new_secret,
            "useJwksUrl": "true"
        },
        "alias": PROVIDER_ALIAS,
        "providerId": "oidc",
        "enabled": "true"
    }
)

print("Update secret:", update_resp.status_code, update_resp.text)
