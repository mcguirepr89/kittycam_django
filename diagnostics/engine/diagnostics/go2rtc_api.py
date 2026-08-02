from diagnostics.engine import DiagnosticResult
from diagnostics.services.go2rtc_api import check_api


SUMMARIES = {
    "reachable":
        "Django can reach the go2rtc API.",

    "unreachable":
        "Django cannot reach the go2rtc API.",

    "diagnostic_failed":
    "The diagnostic could not be completed.",
}


def run(camera):
    """
    Run the go2rtc API connectivity diagnostic.
    """

    result = check_api(camera)

    return DiagnosticResult(
        name="go2rtc_api",
        success=result["success"],
        status=result["status"],
        summary=SUMMARIES.get(
            result["status"],
            "Unknown go2rtc API status.",
        ),
        details=result["message"],
        metadata=result["metadata"],
        )
