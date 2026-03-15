from __future__ import annotations

"""Fetch and lightly clean job descriptions from URLs.

This is intentionally generic: it tries to work for common job boards by
fetching the HTML, then extracting visible paragraph text. It will not
be perfect for every site, but is often "good enough" as input to the
downstream analysis / AI steps.
"""

from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def fetch_job_description(url: str, timeout: int = 20) -> str:
    """Return a plain-text job description extracted from the given URL.

    If anything goes wrong (network, parsing), we raise a helpful
    RuntimeError so the UI can show a friendly message.
    """
    if not url.strip():
        raise RuntimeError("Empty URL.")

    parsed = urlparse(url)
    if not parsed.scheme:
        url = "https://" + url.lstrip("/")

    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(f"Could not fetch URL: {exc}") from exc

    soup = BeautifulSoup(resp.text, "html.parser")

    # Try a few common containers first
    main = (
        soup.find("section", attrs={"id": "job-description"})
        or soup.find("div", attrs={"id": "job-description"})
        or soup.find("div", attrs={"class": lambda c: c and "description" in c.lower()})
        or soup.body
    )

    if not main:
        main = soup

    texts = []
    for p in main.find_all(["p", "li"]):
        txt = p.get_text(" ", strip=True)
        if len(txt) < 20:
            continue

        texts.append(txt)

    if not texts:
        # Fallback to whole page text
        body_text = soup.get_text(" ", strip=True)
        if not body_text:
            raise RuntimeError("Page did not contain readable text.")
        return body_text

    return "\n".join(texts)

