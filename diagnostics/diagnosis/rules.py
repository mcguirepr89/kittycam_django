from diagnostics.diagnosis.diagnosis import Diagnosis
from diagnostics.diagnosis.evidence import Evidence


def diagnose_healthy(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    Every diagnostic reports a healthy status.
    """

    if not evidence.is_healthy():
        return None

    return Diagnosis(
        healthy=True,
        severity="success",
        headline="Camera Online",
        message="Everything appears to be working normally.",
        diagnostics=list(evidence.all_results()),
    )


def diagnose_browser_offline(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    The browser cannot reach the KittyCam server.

    Since every other diagnostic depends on browser access,
    this takes precedence over all remaining failures.
    """

    if not evidence.has_status(
        "browser",
        "unreachable",
    ):
        return None

    return Diagnosis(
        healthy=False,
        severity="error",
        headline="Cannot Reach KittyCam",
        message=(
            "This browser cannot reach the KittyCam server. "
            "Verify that this device is connected to your "
            "Headscale network."
        ),
        diagnostics=list(evidence.all_results()),
    )


def diagnose_camera_offline(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    Django cannot reach the camera via ICMP.
    """

    if not evidence.has_status(
        "ping_camera",
        "unreachable",
    ):
        return None

    return Diagnosis(
        healthy=False,
        severity="error",
        headline="Cannot Reach Camera",
        message=(
            "The camera did not respond to a network ping. "
            "Verify that the camera is powered on and "
            "connected to your network."
        ),
        diagnostics=list(evidence.all_results()),
    )


def diagnose_generic_failure(
    evidence: Evidence,
) -> Diagnosis:
    """
    Final fallback.

    This function should always be the last entry in RULES.
    """

    return Diagnosis(
        healthy=False,
        severity="error",
        headline="Camera Needs Attention",
        message=(
            "One or more diagnostics detected a problem. "
            "See the diagnostic details below."
        ),
        diagnostics=list(evidence.all_results()),
    )


RULES = (
    diagnose_healthy,
    diagnose_browser_offline,
    diagnose_camera_offline,
    diagnose_generic_failure,
)