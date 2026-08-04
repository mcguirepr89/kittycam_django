from diagnostics.diagnosis.diagnosis import Diagnosis
from diagnostics.diagnosis.evidence import Evidence


class DiagnosisRule:
    """
    Base class for diagnosis rules.

    Rules are evaluated in order. The first rule to return a
    Diagnosis wins. Returning None indicates that the rule does
    not apply to the supplied evidence.
    """

    def diagnose(
        self,
        evidence: Evidence,
    ) -> Diagnosis | None:

        return None


class HealthyRule(DiagnosisRule):
    """
    Every diagnostic reports a healthy status.
    """

    def diagnose(
        self,
        evidence: Evidence,
    ) -> Diagnosis | None:

        if not evidence.is_healthy():
            return None

        return Diagnosis(
            healthy=True,
            severity="success",
            headline="Camera Online",
            message="Everything appears to be working normally.",
            diagnostics=list(evidence.all_results()),
        )


class BrowserOfflineRule(DiagnosisRule):
    """
    The browser cannot reach the KittyCam server.

    Since every other diagnostic depends on browser access,
    this takes precedence over all remaining failures.
    """

    def diagnose(
        self,
        evidence: Evidence,
    ) -> Diagnosis | None:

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

class CameraOfflineRule(DiagnosisRule):
    """
    Django cannot PING the camera.

    """

    def diagnose(
        self,
        evidence: Evidence,
    ) -> Diagnosis | None:

        if not evidence.has_status(
            "ping_camera",
            "unreachable",
        ):
            return None

        return Diagnosis(
            healthy=False,
            severity="error",
            headline="Cannot PING camera.",
            message=(
                "Django didn't get a PONG when trying to PING the camera. "
                "Verify that the camera is plugged in and connected "
                "to your network."
            ),
            diagnostics=list(evidence.all_results()),
        )
    
class GenericFailureRule(DiagnosisRule):
    """
    Final fallback rule.

    This rule intentionally matches everything that reaches it.
    """

    def diagnose(
        self,
        evidence: Evidence,
    ) -> Diagnosis | None:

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
    HealthyRule(),
    BrowserOfflineRule(),
    CameraOfflineRule(),
    GenericFailureRule(),
)