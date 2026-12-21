#!/usr/bin/env python3
"""Publish the prepared cybersecurity career-roadmap carousel to Instagram."""
import os
import time
from pathlib import Path

import post_daily as daily

ROOT = Path(__file__).resolve().parent.parent
CAMPAIGN = ROOT / "posts" / "cyber-career-roadmap"
SLIDE_COUNT = 6


def response_json(response, operation):
    daily.raise_for_graph_error(response, operation)
    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError(f"Instagram {operation} returned invalid JSON.") from exc
    if not isinstance(payload, dict):
        raise RuntimeError(f"Instagram {operation} returned an unexpected response.")
    return payload


def create_container(url, data, operation):
    response = daily.requests.post(url, data=data, timeout=60)
    payload = response_json(response, operation)
    container_id = payload.get("id")
    if not container_id:
        raise RuntimeError(f"Instagram {operation} response did not include a container ID.")
    return container_id


def wait_until_ready(container_id, token):
    for _ in range(20):
        response = daily.requests.get(
            f"{daily.GRAPH}/{container_id}",
            params={"fields": "status_code", "access_token": token},
            timeout=30,
        )
        payload = response_json(response, "carousel status check")
        status = payload.get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram carousel processing failed: {payload}")
        time.sleep(6)
    raise RuntimeError("Instagram carousel processing timed out.")


def publish(account_id, token, site_base):
    image_urls = [
        f"{site_base}/posts/cyber-career-roadmap/slide-{number:02d}.jpg"
        for number in range(1, SLIDE_COUNT + 1)
    ]

    for image_url in image_urls:
        response = daily.requests.get(image_url, stream=True, timeout=30)
        try:
            daily.raise_for_graph_error(response, "carousel image check")
            content_type = response.headers.get("content-type", "").split(";", 1)[0].lower()
            if content_type != "image/jpeg":
                raise RuntimeError(
                    f"Carousel image URL did not return JPEG content: {image_url}"
                )
        finally:
            response.close()

    child_ids = []
    for image_url in image_urls:
        child_ids.append(create_container(
            f"{daily.GRAPH}/{account_id}/media",
            {
                "image_url": image_url,
                "is_carousel_item": "true",
                "access_token": token,
            },
            "carousel item creation",
        ))

    caption = (CAMPAIGN / "caption.txt").read_text(encoding="utf-8").strip()
    carousel_id = create_container(
        f"{daily.GRAPH}/{account_id}/media",
        {
            "media_type": "CAROUSEL",
            "children": ",".join(child_ids),
            "caption": caption,
            "access_token": token,
        },
        "carousel creation",
    )
    wait_until_ready(carousel_id, token)

    response = daily.requests.post(
        f"{daily.GRAPH}/{account_id}/media_publish",
        data={"creation_id": carousel_id, "access_token": token},
        timeout=60,
    )
    result = response_json(response, "carousel publishing")
    media_id = result.get("id")
    if not media_id:
        raise RuntimeError("Instagram publish response did not include a media ID.")
    return media_id


def main():
    account_id = os.environ["IG_ACCOUNT_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]
    site_base = os.environ.get(
        "SITE_BASE", "https://aichintu.github.io/cyber-heroes-academy"
    ).rstrip("/")
    media_id = publish(account_id, token, site_base)
    print("Published carousel, media id:", media_id)


if __name__ == "__main__":
    main()
