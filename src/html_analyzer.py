import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin


def analyze_html(url):
    """
    Analyse le contenu HTML d'une page web
    pour extraire quelques caractéristiques liées au phishing.
    """

    # Ajouter https:// si nécessaire
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed_url = urlparse(url)
    domain = parsed_url.hostname

    if not domain:
        raise ValueError("URL invalide")

    features = {}

    # Télécharger la page (sans suivre automatiquement les redirections)
    try:
        response = requests.get(
            url,
            timeout=5,
            headers={"User-Agent": "Mozilla/5.0"},
            allow_redirects=False
        )

        html = response.text
        status_code = response.status_code

    except requests.RequestException:
        print("Impossible d'accéder à la page.")
        return None

    soup = BeautifulSoup(html, "html.parser")

    # استخراج الروابط والموارد
    links = soup.find_all("a", href=True)
    resources = soup.find_all(["img", "script", "link"])

    # 1. request_url
    external_resources = 0

    for resource in resources:
        link = resource.get("src") or resource.get("href")

        if link:
            absolute_link = urljoin(url, link)
            resource_domain = urlparse(absolute_link).hostname

            if resource_domain and resource_domain != domain:
                external_resources += 1

    if resources:
        ratio = external_resources / len(resources)

        if ratio < 0.22:
            features["request_url"] = 1
        elif ratio < 0.61:
            features["request_url"] = 0
        else:
            features["request_url"] = -1
    else:
        features["request_url"] = 1

    # 2. url_of_anchor
    external_anchors = 0

    for anchor in links:
        href = anchor.get("href", "")
        absolute_link = urljoin(url, href)
        anchor_domain = urlparse(absolute_link).hostname

        if anchor_domain and anchor_domain != domain:
            external_anchors += 1

    if links:
        anchor_ratio = external_anchors / len(links)

        if anchor_ratio < 0.31:
            features["url_of_anchor"] = 1
        elif anchor_ratio <= 0.67:
            features["url_of_anchor"] = 0
        else:
            features["url_of_anchor"] = -1
    else:
        features["url_of_anchor"] = 1

    # 3. links_in_tags
    tags_with_links = soup.find_all(["meta", "script", "link"])
    external_tag_links = 0

    for tag in tags_with_links:
        link = tag.get("href") or tag.get("src")

        if link:
            absolute_link = urljoin(url, link)
            tag_domain = urlparse(absolute_link).hostname

            if tag_domain and tag_domain != domain:
                external_tag_links += 1

    if tags_with_links:
        tag_ratio = external_tag_links / len(tags_with_links)

        if tag_ratio < 0.17:
            features["links_in_tags"] = 1
        elif tag_ratio < 0.81:
            features["links_in_tags"] = 0
        else:
            features["links_in_tags"] = -1
    else:
        features["links_in_tags"] = 1

    # 4. sfh (Server Form Handler)
    forms = soup.find_all("form")
    suspicious_forms = 0

    for form in forms:
        action = form.get("action", "")

        if action == "" or action == "about:blank":
            suspicious_forms += 1

        elif action:
            action_url = urljoin(url, action)
            action_domain = urlparse(action_url).hostname

            if action_domain and action_domain != domain:
                suspicious_forms += 1

    if not forms:
        features["sfh"] = 1
    elif suspicious_forms:
        features["sfh"] = -1
    else:
        features["sfh"] = 1

    # 5. submitting_to_email
    email_forms = html.lower().count("mailto:")

    features["submitting_to_email"] = (
        -1 if email_forms > 0 else 1
    )

    # 6. abnormal_url
    features["abnormal_url"] = (
        1 if domain in response.url else -1
    )

    # 7. redirect
    features["redirect"] = (
        -1 if status_code in [301, 302, 303, 307, 308] else 1
    )

    # 8. on_mouseover
    mouseover = soup.find_all(
        attrs={"onmouseover": True}
    )

    features["on_mouseover"] = (
        -1 if mouseover else 1
    )

    # 9. rightclick
    rightclick = soup.find_all(
        attrs={"oncontextmenu": True}
    )

    features["rightclick"] = (
        -1 if rightclick else 1
    )

    # 10. popupwindow
    popup_keywords = ["window.open", "popup"]

    popup_found = any(
        keyword in html.lower()
        for keyword in popup_keywords
    )

    features["popupwindow"] = (
        -1 if popup_found else 1
    )

    # 11. iframe
    iframes = soup.find_all("iframe")

    features["iframe"] = (
        -1 if iframes else 1
    )

    return features