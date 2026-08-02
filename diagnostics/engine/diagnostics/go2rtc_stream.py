import time

from diagnostics.engine import DiagnosticResult
from diagnostics.services.go2rtc_stream import get_stream_snapshot


SAMPLE_DELAY = 1.0
MAX_ATTEMPTS = 3


SUMMARIES = {
    "healthy":
        "Stream is actively receiving data.",

    "producer_stalled":
        "The camera is not sending media to go2rtc.",

    "no_producer":
        "go2rtc does not have an active stream producer.",

    "authentication_failed":
        "go2rtc stream could not authenticate with the camera.",

    "camera_unreachable":
        "Camera could not be reached.",

    "camera_timeout":
        "Camera did not respond.",

    "misconfigured_rtsp_url":
        "The RTSP URL is misconfigured.",

    "go2rtc_unreachable":
        "Django could not reach the go2rtc stream.",

    "go2rtc_error":
        "go2rtc stream returned an error.",

    "snapshot":
        "Unable to determine stream health.",

    "diagnostic_failed":
    "The diagnostic could not be completed.",
}


def _service_failure(result):
    """
    Convert a failed service result into a DiagnosticResult.
    """

    return DiagnosticResult(
        name="go2rtc_stream",
        success=result["success"],
        status=result["status"],
        summary=SUMMARIES.get(
            result["status"],
            "Unknown go2rtc stream status.",
        ),
        details=result.get("message"),
        metadata=result["metadata"],
    )


def _healthy_result(snapshot):
    """
    Return a healthy stream diagnostic result.
    """

    return DiagnosticResult(
        name="go2rtc_stream",
        success=True,
        status="healthy",
        summary=SUMMARIES["healthy"],
        metadata=snapshot["metadata"],
    )


def run(camera):
    """
    Verify that the producer is actively receiving media.

    Multiple samples are used because a stream may be initializing
    when diagnostics begin.
    """

    last_metadata = {}

    for attempt in range(MAX_ATTEMPTS):

        first = get_stream_snapshot(camera)

        #
        # Any service-level failure is returned immediately.
        #
        if first["status"] != "snapshot":

            return _service_failure(first)

        time.sleep(SAMPLE_DELAY)

        second = get_stream_snapshot(camera)

        if second["status"] != "snapshot":

            return _service_failure(second)

        first_bytes = first["metadata"]["producer_bytes"]
        second_bytes = second["metadata"]["producer_bytes"]

        last_metadata = dict(second["metadata"])

        if (
            first_bytes is not None
            and second_bytes is not None
            and second_bytes > first_bytes
        ):

            last_metadata["attempt"] = attempt + 1

            return _healthy_result(
                {
                    "metadata": last_metadata,
                }
            )

    #
    # All attempts completed without observing progress.
    #
    last_metadata["first_bytes"] = first_bytes
    last_metadata["second_bytes"] = second_bytes
    last_metadata["attempts"] = MAX_ATTEMPTS

    return DiagnosticResult(
        name="go2rtc_stream",
        success=True,
        status="producer_stalled",
        summary=SUMMARIES["producer_stalled"],
        details=(
            "bytes_recv did not increase after "
            f"{MAX_ATTEMPTS} attempts "
            f"({first_bytes} → {second_bytes})."
        ),
        metadata=last_metadata,
    )