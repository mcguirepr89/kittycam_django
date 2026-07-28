import json

from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlparse, urlunparse
from urllib.request import urlopen

from diagnostics.services import service_result


REQUEST_TIMEOUT = 5


ERROR_PATTERNS = {
    "wrong user/pass": "authentication_failed",
    "no route to host": "camera_unreachable",
    "i/o timeout": "camera_timeout",
    "invalid userinfo": "misconfigured_rtsp_url",
}


def _build_api_url(viewer_url):
    """
    Convert a go2rtc viewer URL into its corresponding API endpoint.

    Example:

        https://kittycam.internal/stream.html?src=kittycam

    becomes:

        https://kittycam.internal/api/streams?src=kittycam&video=all&audio=all&microphone
    """

    parsed = urlparse(viewer_url)
    stream_name = parse_qs(parsed.query)["src"][0]

    return urlunparse(
        (
            parsed.scheme,
            parsed.netloc,
            "/api/streams",
            "",
            f"src={stream_name}&video=all&audio=all&microphone",
            "",
        )
    )


def _classify_text_response(api_url, text):
    """
    Interpret plain-text responses returned by go2rtc.
    """

    text = text.strip()

    for pattern, status in ERROR_PATTERNS.items():

        if pattern in text:

            return service_result(
                success=True,
                status=status,
                message=text,
                api_url=api_url,
                producer=False,
                consumer=False,
            )

    return service_result(
        success=True,
        status="go2rtc_error",
        message=text,
        api_url=api_url,
        producer=False,
        consumer=False,
    )


def get_stream_status(camera):
    """
    Query go2rtc for the current status of a stream.
    """

    api_url = _build_api_url(camera.viewer_url)

    #
    # Retrieve response from go2rtc.
    #
    try:

        with urlopen(api_url, timeout=REQUEST_TIMEOUT) as response:
            raw_body = response.read().decode("utf-8")

    except HTTPError as exc:

        body = exc.read().decode("utf-8")

        return _classify_text_response(
            api_url,
            body,
        )

    except TimeoutError:

        return service_result(
            success=True,
            status="camera_timeout",
            message="Timed out waiting for go2rtc stream.",
            api_url=api_url,
            producer=False,
            consumer=False,
        )

    except URLError as exc:

        return service_result(
            success=False,
            status="go2rtc_unreachable",
            message=str(exc),
            api_url=api_url,
            producer=False,
            consumer=False,
        )

    #
    # Parse JSON.
    #
    try:

        payload = json.loads(raw_body)

    except json.JSONDecodeError:

        return _classify_text_response(
            api_url,
            raw_body,
        )

    producers = payload.get("producers", [])
    consumers = payload.get("consumers", [])

    if producers and consumers:

        return service_result(
            success=True,
            status="healthy",
            api_url=api_url,
            producer=True,
            consumer=True,
        )

    if producers:

        return service_result(
            success=True,
            status="producer_present_but_no_consumer",
            api_url=api_url,
            producer=True,
            consumer=False,
        )

    return service_result(
        success=True,
        status="no_consumers",
        api_url=api_url,
        producer=False,
        consumer=False,
    )
