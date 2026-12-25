import json
import random
import time
import urllib.error
import urllib.request

API = "http://api:8000"
SECONDS = 30  # length of each phase


def link(url):
    return ("/check", {"url": url})


SAFE = [link("https://google.com"), link("https://github.com")]
SUSPICIOUS = [link("http://example.com/free-gift"), link("http://a.b.c.d.example.com")]
DANGEROUS = [link("http://192.168.1.1/login-verify"), link("http://admin@10.0.0.1/bank")]
ERRORS = [("/nothing", None), ("/check", {})]  # 404 and 422

PHASES = [  # name, requests per second, what is sent
    ("calm", 1, SAFE),
    ("rush hour", 8, SAFE + SUSPICIOUS),
    ("phishing attack", 5, DANGEROUS),
    ("errors", 3, ERRORS),
    ("calm again", 1, SAFE),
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

random.seed(42)  # same traffic on every run
for name, speed, requests in PHASES:
    print("---", name)
    for _ in range(speed * SECONDS):
        path, data = random.choice(requests)
        print(path, call(path, data))
        time.sleep(1 / speed)