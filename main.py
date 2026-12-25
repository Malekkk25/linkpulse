import ipaddress
import time
from collections import Counter, deque
from urllib.parse import urlparse

from fastapi import FastAPI
from pydantic import BaseModel
from observability import link_checked, setup

app = FastAPI(title="LinkPulse")
setup(app)
START = time.time()  # when the app started
WORDS = ["login", "verify", "password", "bank", "free", "gift"]
counts = Counter()  # number of links per verdict
recent = deque(maxlen=5)  # keeps only the last 5 links


# The data the user must send
class Link(BaseModel):
    url: str


# True if the host is an IP address instead of a name
def is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def analyse(url):
    full = url if "://" in url else "http://" + url
    parts = urlparse(full)
    host = parts.hostname or ""

    # Each rule: (problem found?, points, explanation)
    rules = [
        (parts.scheme != "https", 20, "No HTTPS: data is not encrypted"),
        (is_ip(host), 30, "Uses an IP address instead of a domain name"),
        ("@" in parts.netloc, 25, "The @ symbol hides the real destination"),
        (host.count(".") > 3, 15, "Too many subdomains"),
        ("xn--" in host, 20, "Domain may imitate another with lookalike letters"),
        (any(w in full.lower() for w in WORDS), 20, "Contains a common phishing word"),
        (len(full) > 75, 10, "Unusually long link"),
    ]
    reasons = [text for found, _, text in rules if found]
    score = min(sum(points for found, points, _ in rules if found), 100)

    # Turn the score into a verdict and an advice
    if score >= 60:
        verdict, advice = "DANGEROUS", "Do not open this link."
    elif score >= 30:
        verdict, advice = "SUSPICIOUS", "Check the sender before opening it."
    else:
        verdict, advice = "LOW RISK", "No major warning, but stay careful."

    return {
        "url": url,
        "verdict": verdict,
        "score": f"{score}/100",
        "summary": f"{len(reasons)} warning(s) out of {len(rules)} checks",
        "reasons": reasons,
        "advice": advice,
    }


# Is the service alive, and for how long?
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "message": "LinkPulse is running and ready to analyse links",
        "uptime_seconds": int(time.time() - START),
    }


# Analyse one link and remember the result
@app.post("/check")
def check(link: Link):
    result = analyse(link.url)
    link_checked(link.url, result["verdict"])
    counts[result["verdict"]] += 1
    recent.appendleft({"url": link.url, "verdict": result["verdict"]})
    return result


# What has been analysed since the app started?
@app.get("/stats")
def stats():
    total = sum(counts.values())
    return {
        "message": f"{total} link(s) analysed, {counts['DANGEROUS']} dangerous",
        "by_verdict": counts,
        "recent": list(recent),
    }