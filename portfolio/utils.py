from urllib.parse import parse_qs, urlparse


def _strip_prefix(text, prefix):
    # str.removeprefix() only exists on Python 3.9+, so this works on older cPanel Python versions too.
    return text[len(prefix):] if text.startswith(prefix) else text


def video_embed_url(url):
    """Turn a YouTube or Vimeo link into a privacy-friendly embed URL.

    Returns None if the link is empty or not a supported video link.
    Only the embed link is stored in the page, so videos never use your server bandwidth.
    """
    if not url:
        return None

    parsed = urlparse(url.strip())
    host = _strip_prefix(_strip_prefix(parsed.netloc.lower(), "www."), "m.")
    parts = [p for p in parsed.path.split("/") if p]

    if host == "vimeo.com" and parts:
        video_id = parts[-1]
        return f"https://player.vimeo.com/video/{video_id}" if video_id.isdigit() else None

    video_id = None
    if host == "youtu.be" and parts:
        video_id = parts[0]
    elif host == "youtube.com":
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [None])[0]
        elif len(parts) >= 2 and parts[0] in ("embed", "shorts", "live"):
            video_id = parts[1]

    if video_id and all(ch.isalnum() or ch in "-_" for ch in video_id):
        return f"https://www.youtube-nocookie.com/embed/{video_id}"
    return None






# from urllib.parse import parse_qs, urlparse


# def video_embed_url(url):
#     """Turn a YouTube or Vimeo link into a privacy-friendly embed URL.

#     Returns None if the link is empty or not a supported video link.
#     Only the embed link is stored in the page, so videos never use your server bandwidth.
#     """
#     if not url:
#         return None

#     parsed = urlparse(url.strip())
#     host = parsed.netloc.lower().removeprefix("www.").removeprefix("m.")
#     parts = [p for p in parsed.path.split("/") if p]

#     if host == "vimeo.com" and parts:
#         video_id = parts[-1]
#         return f"https://player.vimeo.com/video/{video_id}" if video_id.isdigit() else None

#     video_id = None
#     if host == "youtu.be" and parts:
#         video_id = parts[0]
#     elif host == "youtube.com":
#         if parsed.path == "/watch":
#             video_id = parse_qs(parsed.query).get("v", [None])[0]
#         elif len(parts) >= 2 and parts[0] in ("embed", "shorts", "live"):
#             video_id = parts[1]

#     if video_id and all(ch.isalnum() or ch in "-_" for ch in video_id):
#         return f"https://www.youtube-nocookie.com/embed/{video_id}"
#     return None
