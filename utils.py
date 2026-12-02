import re
import math
from urllib.parse import urlparse

SUSPICIOUS_TLDS = ["tk", "ml", "ga", "cf", "gq", "xyz", "top", "buzz"]
SHORTENERS = ["bit.ly", "tinyurl.com", "goo.gl", "t.co", "is.gd", "cutt.ly"]
PHISHING_KEYWORDS = ["verify your account", "click here", "urgent", "account suspended",
                     "confirm your identity", "login immediately", "update payment",
                     "winner", "lottery", "prize claim", "bank account", "password reset",
                     "limited time", "act now", "free money", "you have won"]


def extract_urls(text):
    return re.findall(r"https?://\S+|www\.\S+", str(text))


def scan_urls(urls):
    risky = []
    for url in urls:
        u = url.lower()
        domain = urlparse(u if u.startswith("http") else "http://" + u).netloc
        reasons = []
        if any(domain.endswith("." + t) or domain == t for t in SUSPICIOUS_TLDS):
            reasons.append("suspicious TLD")
        if domain in SHORTENERS:
            reasons.append("URL shortener")
        if u.count("-") > 3:
            reasons.append("too many hyphens")
        if re.search(r"\d+\.\d+\.\d+\.\d+", domain):
            reasons.append("raw IP address")
        if reasons:
            risky.append({"url": url, "reasons": reasons})
    return risky


def phishing_score(text):
    t = str(text).lower()
    hits = [kw for kw in PHISHING_KEYWORDS if kw in t]
    urls = extract_urls(text)
    risky = scan_urls(urls)
    score = min(100, len(hits) * 12 + len(risky) * 20 + (10 if urls else 0))
    return score, hits, risky


def spam_risk_score(ml_spam_prob, phish_score, risky_urls):
    score = ml_spam_prob * 60 + (phish_score / 100) * 40
    if risky_urls:
        score = min(100, score + 5)
    return round(score, 1)


def risk_level(score):
    if score >= 70:
        return "HIGH", "red"
    if score >= 40:
        return "MEDIUM", "orange"
    return "LOW", "green"


def sender_reputation(sender, blacklist, whitelist):
    s = str(sender).lower()
    if any(w["item"].lower() == s for _, w in whitelist.iterrows()):
        return "TRUSTED (Whitelisted)", "green"
    if any(b["item"].lower() == s for _, b in blacklist.iterrows()):
        return "BLOCKED (Blacklisted)", "red"
    return "UNKNOWN", "gray"