from diagnostics.diagnosis.diagnosis import Diagnosis
from diagnostics.diagnosis.evidence import Evidence


def _diagnosis(
    evidence: Evidence,
    *,
    healthy: bool = False,
    severity: str = "error",
    headline: str,
    message: str,
) -> Diagnosis:
    """
    Construct a Diagnosis while automatically attaching the
    collected diagnostic evidence.
    """

    return Diagnosis(
        healthy=healthy,
        severity=severity,
        headline=headline,
        message=message,
        diagnostics=list(evidence.all_results()),
    )


def diagnose_healthy(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    Every diagnostic completed successfully and reported a
    healthy system.
    """

    if not evidence.is_healthy():
        return None

    return _diagnosis(
        evidence,
        healthy=True,
        severity="success",
        headline="Camera Online",
        message="Everything appears to be working normally.",
    )


def diagnose_browser_offline(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    The user's browser cannot reach KittyCam.

    Django may still be able to reach the backend services,
    but the browser cannot communicate with them.
    """

    if not evidence.has_status(
        "browser",
        "unreachable",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Cannot Reach KittyCam",
        message=(
            "This browser cannot reach KittyCam. "
            "Verify that this device is connected to your "
            "Headscale/Tailscale network and can access the "
            "KittyCam server."
        ),
    )


def diagnose_go2rtc_api_unreachable(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    Django cannot communicate with go2rtc.

    Since go2rtc is unavailable, no stream diagnostics could
    be performed.
    """

    if not evidence.has_status(
        "go2rtc_api",
        "unreachable",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Cannot Reach go2rtc",
        message=(
            "KittyCam could not communicate with the configured "
            "go2rtc server. Verify that the service is running "
            "and that its configured URL is correct."
        ),
    )


def diagnose_camera_offline(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    The camera appears to be offline.

    Prefer the dedicated network diagnostic when available,
    but also recognize the stream diagnostic's
    'camera_unreachable' status.
    """

    if not (
        evidence.has_status(
            "camera_network",
            "unreachable",
        )
        or
        evidence.has_status(
            "go2rtc_stream",
            "camera_unreachable",
        )
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Camera Offline",
        message=(
            "The camera could not be reached on the network. "
            "Verify that it is powered on, connected to your "
            "network, and configured with the correct IP "
            "address."
        ),
    )


def diagnose_camera_timeout(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    The camera accepted the connection but failed to respond
    before the timeout expired.
    """

    if not evidence.has_status(
        "go2rtc_stream",
        "camera_timeout",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Camera Timed Out",
        message=(
            "The camera did not respond before the timeout "
            "expired. This may indicate that the camera is "
            "busy, restarting, overloaded, or experiencing "
            "network problems."
        ),
    )


def diagnose_authentication_failed(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    go2rtc could connect to the camera but the camera rejected
    the supplied credentials.
    """

    if not evidence.has_status(
        "go2rtc_stream",
        "authentication_failed",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Camera Authentication Failed",
        message=(
            "The camera rejected the configured username or "
            "password. Verify the RTSP credentials configured "
            "for this camera."
        ),
    )

def diagnose_misconfigured_rtsp_url(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    The configured RTSP URL appears to be invalid.
    """

    if not evidence.has_status(
        "go2rtc_stream",
        "misconfigured_rtsp_url",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Invalid Camera Configuration",
        message=(
            "The configured RTSP URL appears to be invalid. "
            "Verify the camera's RTSP URL, hostname, port, "
            "and path in the KittyCam configuration."
        ),
    )


def diagnose_producer_stalled(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    The stream producer stopped delivering data after the
    connection was successfully established.
    """

    if not evidence.has_status(
        "go2rtc_stream",
        "producer_stalled",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Camera Stopped Streaming",
        message=(
            "The camera established a stream but stopped "
            "sending video. This may indicate that the camera "
            "is overloaded, restarting, or experiencing an "
            "intermittent network problem."
        ),
    )


def diagnose_no_producer(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    go2rtc does not currently have an active producer for the
    configured stream.
    """

    if not evidence.has_status(
        "go2rtc_stream",
        "no_producer",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="No Camera Stream Available",
        message=(
            "go2rtc could not find an active video source for "
            "this camera. Verify that the stream is configured "
            "correctly and that the camera is capable of "
            "providing an RTSP stream."
        ),
    )


def diagnose_go2rtc_stream_unreachable(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    The stream diagnostic reported that go2rtc became
    unreachable while attempting to inspect the stream.

    Normally this should be uncommon because the go2rtc API
    diagnostic executes first, but this rule remains as a
    safeguard against transient failures.
    """

    if not evidence.has_status(
        "go2rtc_stream",
        "go2rtc_unreachable",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="Lost Connection to go2rtc",
        message=(
            "KittyCam lost communication with go2rtc while "
            "checking the stream. Verify that the go2rtc "
            "service is still running and reachable."
        ),
    )


def diagnose_go2rtc_error(
    evidence: Evidence,
) -> Diagnosis | None:
    """
    go2rtc returned an unexpected internal error.
    """

    if not evidence.has_status(
        "go2rtc_stream",
        "go2rtc_error",
    ):
        return None

    return _diagnosis(
        evidence,
        headline="go2rtc Reported an Error",
        message=(
            "go2rtc encountered an unexpected internal error "
            "while processing the camera stream. Review the "
            "go2rtc logs for additional details."
        ),
    )


def diagnose_generic_failure(
    evidence: Evidence,
) -> Diagnosis:
    """
    Final fallback.

    Every known condition should ideally be handled by a
    more specific rule. This diagnosis is only returned when
    none of those rules apply.
    """

    return _diagnosis(
        evidence,
        headline="Camera Needs Attention",
        message=(
            "One or more diagnostics detected a problem, but "
            "KittyCam could not determine a more specific "
            "cause."
        ),
    )


RULES = (
    diagnose_healthy,
    diagnose_browser_offline,
    diagnose_go2rtc_api_unreachable,
    diagnose_camera_offline,
    diagnose_camera_timeout,
    diagnose_authentication_failed,
    diagnose_misconfigured_rtsp_url,
    diagnose_producer_stalled,
    diagnose_no_producer,
    diagnose_go2rtc_stream_unreachable,
    diagnose_go2rtc_error,
    diagnose_generic_failure,
)