import requests
import time

URL = "http://127.0.0.1:5000/add-log"

payload = {
    "user": "jai",          # MUST EXIST IN DB
    "application": "AuthService",
    "level": "ERROR",
    "message": "Login failed due to invalid password"
}

while True:
    try:
        response = requests.post(URL, json=payload, timeout=3)

        if response.status_code == 201:
            print("✅ Log sent successfully")
        else:
            print("❌ Failed to send log:", response.text)

    except Exception as e:
        print("⚠️ Server not reachable:", e)

    time.sleep(5)

