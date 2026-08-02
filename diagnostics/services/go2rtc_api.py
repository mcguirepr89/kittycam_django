from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import urlopen

from diagnostics.services import service_result


REQUEST_TIMEOUT = 7


def _build_api_url(viewer_url):
    """
    Convert a viewer URL into the base go2rtc_stream API endpoint.

    Example:

        https://kittycam.internal/stream.html?src=crunklecam

    becomes:

        https://kittycam.internal/api
    """

    parsed = urlparse(viewer_url)

    return f"{parsed.scheme}://{parsed.netloc}/api"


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