import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import urlopen

from diagnostics.services import service_result

REQUEST_TIMEOUT = 7


def _validate_url(url, *, label="URL"):
    if not isinstance(url, str) or not url.strip():
        raise ValueError(f"{label} must be a non-empty string.")

    cleaned = url.strip().rstrip("/")
    parsed = urlparse(cleaned)

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"{label} is not a valid HTTP(S) URL: {url!r}")

    return cleaned


def _build_api_url(viewer_url, env_var="GO2RTC_API_URL"):
    """
    Return a validated go2rtc API base URL from the environment, or derive it
    from viewer_url (e.g. https://kittycam.internal/stream.html?src=x ->
    https://kittycam.internal/api).
    """
    configured_url = os.getenv(env_var)
    if configured_url is not None and configured_url.strip():
        return _validate_url(configured_url, label=env_var)

    parsed_viewer = urlparse(_validate_url(viewer_url, label="viewer_url"))
    derived_url = f"{parsed_viewer.scheme}://{parsed_viewer.netloc}/api"
    return _validate_url(derived_url, label="derived API URL")

def check_api(camera):
    """
    Determine whether Django can reach the configured go2rtc_stream API.
    """

    api_url = _build_api_url(camera.viewer_url)

    try:

        with urlopen(api_url, timeout=REQUEST_TIMEOUT):

            return service_result(
                success=True,
                status="reachable",
                api_url=api_url,
            )

    except (HTTPError, URLError, TimeoutError) as exc:

        return service_result(
            success=True,
            status="unreachable",
            message=str(exc),
            api_url=api_url,
        )

    except Exception as exc:

        return service_result(
            success=False,
            status="diagnostic_failed",
            message=str(exc),
            api_url=api_url,
        )    
