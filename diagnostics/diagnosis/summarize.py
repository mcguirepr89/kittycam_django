from diagnostics.diagnosis.diagnosis import Diagnosis
from diagnostics.diagnosis.evidence import Evidence


HEALTHY_STATUSES = {
    "reachable",
    "healthy",
}


def summarize(results):
    """
    Convert DiagnosticResults into a user-facing Diagnosis.

    The current implementation simply distinguishes between
    healthy and unhealthy systems. Future versions will use
    rule-based diagnosis built on the Evidence object.
    """

    evidence = Evidence.from_results(results)

    if evidence.is_healthy():

        return Diagnosis(
            healthy=True,
            severity="success",
            headline="Camera Online",
            message="Everything appears to be working normally.",
            diagnostics=results,
        )

    return Diagnosis(
        healthy=False,
        severity="error",
        headline="Camera Needs Attention",
        message=(
            "One or more diagnostics detected a problem. "
            "See the diagnostic details below."
        ),
        diagnostics=results,
    )