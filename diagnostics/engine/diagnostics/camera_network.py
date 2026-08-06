from diagnostics.engine import DiagnosticResult
from diagnostics.services.camera_network import camera_network


SUMMARIES = {
    "reachable":
        "Django can PING the camera.",

    "unreachable":
        "Django cannot PING the camera.",

    "diagnostic_failed":
    "The diagnostic could not be completed.",
}


def run(camera):
    """
    Run the camera PING diagnostic.
    """

    result = camera_network(camera)

    return DiagnosticResult(
        name="camera_network",
        success=result["success"],
        status=result["status"],
        summary=SUMMARIES.get(
            result["status"],
            "Unknown camera PING status.",
        ),
        details=result["message"],
        metadata=result["metadata"],
        )
