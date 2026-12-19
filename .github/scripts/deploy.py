"""Release a single GHCR digest to an image-backed Render service."""

import json
import os
import re
import time
from urllib.error import URLError
from urllib.request import Request, urlopen


def request(url, token=None, payload=None):
    headers = {"Accept": "application/json"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    req = Request(url, data, headers)
    if token:
        req.add_unredirected_header("Authorization", f"Bearer {token}")
    with urlopen(req, timeout=15) as response:
        return json.load(response)


def render(path, payload=None):
    url = f"https://api.render.com/v1/services/{os.environ['RENDER_SERVICE_ID']}"
    return request(url + path, os.environ["RENDER_API_KEY"], payload)


def live_id():
    rows = render("/deploys?status=live&limit=1")
    if not rows:
        return None
    deploy = rows[0]["deploy"]
    if deploy["status"] != "live":
        raise RuntimeError("Unexpected live deployment response")
    return deploy["id"]


def wait_live(deploy_id):
    deadline = time.monotonic() + 720
    while time.monotonic() < deadline:
        status = render(f"/deploys/{deploy_id}")["status"]
        print(f"{deploy_id}: {status}", flush=True)
        if status == "live":
            return
        if status.endswith("_failed") or status in {"canceled", "deactivated", "pre_deploy_failed"}:
            raise RuntimeError(f"Render stopped deployment: {status}")
        time.sleep(10)
    raise TimeoutError("Deployment status uncertain. Inspect Render before retrying.")


def healthy(url, revision):
    for attempt in range(8):
        try:
            result = request(url + "/healthz")
            if (isinstance(result, dict) and result.get("status") == "ok"
                    and result.get("database") == "connected"
                    and result.get("revision") == revision):
                return True
        except (URLError, OSError, ValueError):
            pass
        if attempt < 7:
            time.sleep(5)
    return False


def release(image, url, revision):
    previous = live_id()
    current = render("/deploys", {"imageUrl": image})["id"]
    wait_live(current)
    if healthy(url, revision):
        print(f"Verified {revision} on {url}")
        return

    # Never undo another deployment that superseded this run.
    if not previous or previous == current or live_id() != current:
        raise RuntimeError("Health check failed. No safe rollback target.")
    print(f"Health check failed. Rolling back to {previous}.", flush=True)
    rollback = render("/rollback", {"deployId": previous})
    wait_live(rollback["id"])
    raise RuntimeError("Release failed health checks. Render rollback is live.")


def main():
    for key in ("RENDER_SERVICE_ID", "RENDER_API_KEY", "RENDER_URL", "GH_TOKEN", "IMAGE"):
        if not os.environ.get(key):
            raise RuntimeError(f"Missing {key}")
    repo = os.environ["GITHUB_REPOSITORY"]
    revision = os.environ["GITHUB_SHA"]
    image = os.environ["IMAGE"]
    url = os.environ["RENDER_URL"].rstrip("/")
    if os.environ["RENDER_SERVICE_ID"] == os.getenv("OTHER_SERVICE_ID"):
        raise ValueError("Staging and production must use separate Render services")
    if not re.fullmatch(r"srv-[a-z0-9]+", os.environ["RENDER_SERVICE_ID"]):
        raise ValueError("Invalid Render service ID")
    if not re.fullmatch(r"https://[a-z0-9-]+\.onrender\.com", url):
        raise ValueError("Use the service's HTTPS onrender.com URL")
    if not re.fullmatch(re.escape("ghcr.io/" + repo.lower()) + r"@sha256:[0-9a-f]{64}", image):
        raise ValueError("Expected this repository's immutable GHCR digest")
    head = request(f"https://api.github.com/repos/{repo}/git/ref/heads/main", os.environ["GH_TOKEN"])
    if head["object"]["sha"] != revision:
        raise RuntimeError("A newer main commit exists. Refusing a stale release.")
    details = render("")["serviceDetails"]
    if details.get("healthCheckPath") != "/healthz":
        raise RuntimeError("Set the Render health check path to /healthz first")
    if details["url"].rstrip("/") != url:
        raise RuntimeError("Render service ID and health URL do not match")
    release(image, url, revision)


if __name__ == "__main__":
    main()
