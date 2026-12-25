import json
import random
import time
import urllib.error
import urllib.request

API = "http://api:8000"
LINKS = [
    "https://google.com",                    # low risk
    "https://github.com",                    # low risk
    "https://wikipedia.org",                 # low risk
    "http://example.com/free-gift",          # suspicious
    "http://a.b.c.d.example.com",            # suspicious
    "http://192.168.1.1/login-verify",       # dangerous
    "http://admin@10.0.0.1/bank-password",   # dangerous
]


def call(path, data=None):  # with data it is a POST, without it a GET
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request(API + path, body, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except OSError:
        return 0


# Wait until the API is ready
for _ in range(30):
    if call("/health") == 200:
        break
    time.sleep(1)

for number in range(1, 201):
    action = random.choices(
        ["check", "stats", "health", "bad request", "unknown page"],
        weights=[70, 10, 10, 5, 5],
    )[0]
    if action == "check":
        status = call("/check", {"url": random.choice(LINKS)})
    elif action == "bad request":
        status = call("/check", {})   # error 422
    elif action == "unknown page":
        status = call("/nothing")     # error 404
    else:
        status = call("/" + action)
    print(number, action, status)
    time.sleep(random.uniform(0.1, 1.0))