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
                producer_bytes=None,
            )

    return service_result(
        success=True,
        status="go2rtc_error",
        message=text,
        api_url=api_url,
        producer_bytes=None,
    )


def get_stream_snapshot(camera):
    """
    Retrieve a single snapshot of the stream state from go2rtc.

    This function intentionally does not determine stream health.
    It only reports the current state.
    """

    api_url = _build_api_url(camera.viewer_url)

    try:

        with urlopen(api_url, timeout=REQUEST_TIMEOUT) as response:

            raw_body = response.read().decode("utf-8")

    except HTTPError as exc:

        return _classify_text_response(
            api_url,
            exc.read().decode("utf-8"),
        )

    except TimeoutError:

        return service_result(
            success=True,
            status="camera_timeout",
            message="Timed out waiting for go2rtc stream.",
            api_url=api_url,
            producer_bytes=None,
        )

    except URLError as exc:

        return service_result(
            success=True,
            status="go2rtc_unreachable",
            message=str(exc),
            api_url=api_url,
            producer_bytes=None,
        )

    except Exception as exc:

        return service_result(
            success=False,
            status="diagnostic_failed",
            message=str(exc),
            api_url=api_url,
            producer_bytes=None,
        )
    
    try:

        payload = json.loads(raw_body)

    except json.JSONDecodeError:

        return _classify_text_response(
            api_url,
            raw_body,
        )

    try:

        producers = payload.get("producers", [])

        if not producers:

            return service_result(
                success=True,
                status="no_producer",
                message="go2rtc has no active producer.",
                api_url=api_url,
                producer_bytes=None,
            )

        producer = producers[0]

        return service_result(
            success=True,
            status="snapshot",
            api_url=api_url,
            producer_bytes=producer.get("bytes_recv"),
        )

    except Exception as exc:

        return service_result(
            success=False,
            status="diagnostic_failed",
            message=str(exc),
            api_url=api_url,
            producer_bytes=None,
        )