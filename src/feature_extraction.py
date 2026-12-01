
import re
import socket
from urllib.parse import urlparse

from src.html_analyzer import analyze_html


def extract_features(url):

    # Add HTTP scheme if missing
    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    parsed = urlparse(url)
    domain = parsed.hostname or ""

    features = {}

    # 1. URL Features

    ip_pattern = r"^(?:\d{1,3}\.){3}\d{1,3}$"
    features["having_ip_address"] = -1 if re.match(ip_pattern, domain) else 1

    features["url_length"] = (
        1 if len(url) < 54 else (0 if len(url) <= 75 else -1)
    )

    shorteners = [
        "bit.ly", "tinyurl.com", "goo.gl",
        "t.co", "ow.ly", "is.gd", "buff.ly"
    ]

    features["shortining_service"] = (
        -1 if any(s in domain.lower() for s in shorteners) else 1
    )

    features["having_at_symbol"] = -1 if "@" in url else 1

    features["double_slash_redirecting"] = (
        -1 if url.rfind("//") > 7 else 1
    )

    features["prefix_suffix"] = -1 if "-" in domain else 1

    subdomain_count = len(domain.split("."))

    features["having_sub_domain"] = (
        -1 if subdomain_count > 3
        else (0 if subdomain_count == 3 else 1)
    )

    features["sslfinal_state"] = (
        1 if parsed.scheme == "https" else -1
    )

    # 2. Domain Features

    features["domain_registration_length"] = 0
    features["favicon"] = 1

    try:
        features["port"] = -1 if parsed.port else 1
    except ValueError:
        features["port"] = -1

    features["https_token"] = (
        -1 if "https" in domain.lower() else 1
    )

    # 3. HTML Features

    html_features = [
        "request_url",
        "url_of_anchor",
        "links_in_tags",
        "sfh",
        "submitting_to_email",
        "abnormal_url",
        "redirect",
        "on_mouseover",
        "rightclick",
        "popupwindow",
        "iframe"
    ]

    # Default values if HTML analysis fails
    for feature in html_features:
        features[feature] = 0

    try:
        html_result = analyze_html(url)

        if html_result is not None:
            features.update(html_result)

    except Exception as e:
        print("HTML analysis failed:", e)

    # 4. Other Features

    features["age_of_domain"] = 0

    try:
        socket.getaddrinfo(domain, None)
        features["dnsrecord"] = 1
    except socket.gaierror:
        features["dnsrecord"] = -1

    features["web_traffic"] = 0
    features["page_rank"] = 0
    features["google_index"] = 0
    features["links_pointing_to_page"] = 0
    features["statistical_report"] = 1

    return features

