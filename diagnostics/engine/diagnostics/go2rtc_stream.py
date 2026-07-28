from diagnostics.engine import DiagnosticResult
from diagnostics.services.go2rtc_stream import get_stream_status


SUMMARIES = {
    "healthy":
        "Stream is healthy.",

    "authentication_failed":
        "go2rtc stream could not authenticate with the camera.",

    "camera_unreachable":
        "Camera could not be reached.",

    "camera_timeout":
        "Camera did not respond.",

    "misconfigured_rtsp_url":
        "The RTSP URL is misconfigured.",

    "no_consumers":
        "No consumers are present.",

    "producer_present_but_no_consumer":
        "A producer is present, but there are no consumers.",

    "go2rtc_unreachable":
        "Django could not reach go2rtc stream.",

    "go2rtc_error":
        "go2rtc stream returned an error.",
}


def run(camera):
    """
    Run the go2rtc_stream stream diagnostic.
    """

    result = get_stream_status(camera)

    return DiagnosticResult(
        name="go2rtc_stream",
        success=result["success"],
        status=result["status"],
        summary=SUMMARIES.get(
            result["status"],
            "Unknown go2rtc stream status.",
        ),
        details=result["message"],
        metadata=result["metadata"],
    )
