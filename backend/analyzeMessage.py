import re

def analyzeMessage(data):
    message = data.get("message")
    screenshot = data.get("screenshot")

    raw_text = ""

    if isinstance(message, str) and message.strip():
        raw_text = message.strip()
    elif isinstance(screenshot, str) and screenshot.strip():
        raw_text = screenshot.strip()

    if not raw_text:
        return {"verdict": "Safe"}

    text = raw_text.lower()
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()

    # Fix broken OCR URLs
    text = re.sub(r"https?\s*:\s*/\s*/", "https://", text, flags=re.I)
    text = re.sub(r"https?:/(?!/)", lambda m: m.group(0) + "/", text)
    text = re.sub(r"\s*\.\s*", ".", text)

    # URL extraction
    url_match = re.search(r"(?:https?://|www\.)([a-z0-9.-]+)", text, re.I)
    domain = url_match.group(1) if url_match else None

    official_domains = [
        "idfcbank.com",
        "idfcfirstbank.com",
        "idfcs.in",
        "idfcfs.in",
        "icicibank.com",
        "hdfcbank.com",
        "sbi.co.in",
        "axisbank.com",
        "yesbank.in",
        "kotak.com",
        "pnbindia.in",
        "vodafone.com",
        "vodafone.in",
        "amazon.in",
        "amazon.com",
        "flipkart.com"
    ]

    # ===============================
    # URL-FIRST DECISION
    # ===============================
    if domain:
        is_official = any(
            domain == d or domain.endswith("." + d)
            for d in official_domains
        )

        if is_official:
            return {
                "verdict": "Safe",
                "explanation": "Official and trusted website link detected."
            }

        if re.search(r"\d", domain):
            return {
                "verdict": "Scam",
                "explanation": "Suspicious link containing numbers detected."
            }

        if "-" in domain:
            return {
                "verdict": "Scam",
                "explanation": "Suspicious structure in link detected."
            }

        return {
            "verdict": "Scam",
            "explanation": "Unverified or suspicious link detected."
        }

    # ===============================
    # KEYWORD CHECK
    # ===============================
    scam_keywords = [
        "urgent",
        "urgently",
        "emergency",
        "loan",
        "instant",
        "visit",
        "fee",
        "additional fee",
        "additional charges",
        "additional fees",
        "blocked",
        "suspended",
        "verify"
    ]

    for word in scam_keywords:
        if word in text:
            return {
                "verdict": "Scam",
                "explanation": "Urgent or risky keywords detected."
            }

    return {
        "verdict": "Safe",
        "explanation": "No scam indicators detected."
    }
