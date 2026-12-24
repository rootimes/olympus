"""Preview or publish one post per selected Iris destination."""
import argparse
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


LIMITS = {"instagram": 2200, "discord": 2000, "threads": 500}


class PublishError(Exception):
    def __init__(self, message, *, uncertain=False):
        super().__init__(message)
        self.uncertain = uncertain


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_posts(path, selection):
    posts = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(posts, dict) or not posts or posts.keys() - LIMITS.keys():
        raise ValueError("Supply a JSON object keyed by instagram, discord, or threads.")
    if selection and set(selection) - posts.keys():
        raise ValueError("Every selected platform must have a post in the input.")
    selected = {}
    for platform in dict.fromkeys(selection or posts):
        post = posts[platform]
        if not isinstance(post, dict) or post.keys() - {"text", "image_url"}:
            raise ValueError(f"{platform}: use only text and image_url.")
        text = post.get("text", "")
        image = post.get("image_url")
        if not isinstance(text, str) or len(text) > LIMITS[platform]:
            raise ValueError(f"{platform}: text must be at most {LIMITS[platform]} characters.")
        if platform == "instagram" and not image:
            raise ValueError("instagram: a public JPEG image_url is required.")
        if not text.strip() and not image:
            raise ValueError(f"{platform}: supply text or an image_url.")
        if image is not None:
            if not isinstance(image, str) or any(char.isspace() for char in image):
                raise ValueError(f"{platform}: image_url must be a public HTTPS URL.")
            try:
                url = urlsplit(image)
                valid = url.scheme == "https" and url.hostname and url.username is None
            except ValueError:
                valid = False
            if not valid:
                raise ValueError(f"{platform}: image_url must be a public HTTPS URL.")
        selected[platform] = {"text": text, "image_url": image}
    return selected


def configuration(platform):
    if platform == "discord":
        name = "DISCORD_WEBHOOK_URL"
        webhook = os.environ.get(name, "").strip()
        expected = r"https://discord\.com/api(?:/v[0-9]+)?/webhooks/[0-9]+/[A-Za-z0-9._-]+"
        if not re.fullmatch(expected, webhook):
            raise ValueError(f"Set {name} to the Discord channel webhook URL.")
        return {"webhook": webhook}

    prefix = platform.upper()
    user_id = os.environ.get(f"{prefix}_USER_ID", "").strip()
    if not re.fullmatch(r"[0-9]+", user_id):
        raise ValueError(f"Set {prefix}_USER_ID to the numeric account ID.")
    token = os.environ.get(f"{prefix}_ACCESS_TOKEN", "").strip()
    if not token or not token.isascii() or any(char.isspace() for char in token):
        raise ValueError(f"Set {prefix}_ACCESS_TOKEN to an authorized user token.")
    if platform == "threads":
        origin = "https://graph.threads.com/v1.0"
    else:
        version = os.environ.get("INSTAGRAM_API_VERSION", "v27.0")
        if not re.fullmatch(r"v[0-9]+\.[0-9]+", version):
            raise ValueError("INSTAGRAM_API_VERSION must use vNN.N format.")
        origin = f"https://graph.instagram.com/{version}"
    return {"origin": origin, "user_id": user_id, "token": token}


def request_json(url, *, body=None, token=None, form=False):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if body is not None:
        if form:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            data = urlencode(body).encode("ascii")
        else:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
    request = Request(url, data=data, headers=headers)
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            result = json.load(response)
    except HTTPError as error:
        code = error.code
        error.close()
        raise PublishError(f"HTTP {code}", uncertain=code >= 500 or code == 408) from None
    except (OSError, URLError, HTTPException, UnicodeError, json.JSONDecodeError):
        raise PublishError("No usable API response.", uncertain=True) from None
    if not isinstance(result, dict) or "error" in result:
        raise PublishError("API returned an unexpected response.", uncertain=True)
    return result


def response_id(response):
    identifier = str(response.get("id", ""))
    if not re.fullmatch(r"[0-9]+", identifier):
        raise PublishError("API response did not contain a post or container ID.", uncertain=True)
    return identifier


def wait_for_instagram(origin, container_id, token):
    url = f"{origin}/{container_id}?fields=status_code"
    for attempt in range(5):
        if attempt:
            time.sleep(60)
        status = request_json(url, token=token).get("status_code")
        if status == "FINISHED":
            return
        if status == "PUBLISHED":
            raise PublishError("Instagram reports the container is already published.", uncertain=True)
        if status in ("ERROR", "EXPIRED"):
            raise PublishError(f"Instagram container status: {status}.")
        if status != "IN_PROGRESS":
            raise PublishError("Instagram returned an unknown container status.")
    raise PublishError("Instagram media is still processing.")


def publish(platform, post, config):
    text = post["text"]
    image = post["image_url"]
    container_id = None
    stage = "publish" if platform == "discord" else "create-container"
    try:
        if platform == "discord":
            payload = {"allowed_mentions": {"parse": []}}
            if text.strip():
                payload["content"] = text
            if image:
                payload["embeds"] = [{"image": {"url": image}}]
            response = request_json(f'{config["webhook"]}?wait=true', body=payload)
        else:
            origin, user_id, token = (config[key] for key in ("origin", "user_id", "token"))
            account = f"{origin}/{user_id}"
            if platform == "instagram":
                response = request_json(
                    f"{account}/media", body={"caption": text, "image_url": image}, token=token
                )
                container_id = response_id(response)
                stage = "check-container"
                wait_for_instagram(origin, container_id, token)
                stage = "publish"
                response = request_json(
                    f"{account}/media_publish", body={"creation_id": container_id}, token=token
                )
            else:
                payload = {"media_type": "IMAGE" if image else "TEXT", "access_token": token}
                if image:
                    payload["image_url"] = image
                if text.strip():
                    payload["text"] = text
                response = request_json(f"{account}/threads", body=payload, form=True)
                container_id = response_id(response)
                time.sleep(30)
                stage = "publish"
                response = request_json(
                    f"{account}/threads_publish",
                    body={"creation_id": container_id, "access_token": token},
                    form=True,
                )
        return {"platform": platform, "status": "published", "id": response_id(response)}
    except PublishError as error:
        status = "unknown" if error.uncertain and stage != "create-container" else "failed"
        result = {"platform": platform, "status": status, "stage": stage, "error": str(error)}
        if container_id:
            result["container_id"] = container_id
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON with one object per platform")
    parser.add_argument("--platform", action="append", choices=LIMITS, help="Only process this platform")
    parser.add_argument("--publish", action="store_true", help="Send the posts to the selected APIs")
    options = parser.parse_args()
    try:
        posts = read_posts(options.input, options.platform)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))

    configs = {}
    errors = {}
    for platform in posts:
        try:
            configs[platform] = configuration(platform)
        except ValueError as error:
            errors[platform] = str(error)

    if not options.publish:
        print(json.dumps({"mode": "preview", "posts": posts, "configuration_errors": errors}, indent=2))
        return 0
    if errors:
        print(json.dumps({"mode": "blocked", "configuration_errors": errors}, indent=2))
        return 2

    results = []
    for platform, post in posts.items():
        result = publish(platform, post, configs[platform])
        print(json.dumps(result), flush=True)
        results.append(result)
    return int(any(result["status"] != "published" for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
