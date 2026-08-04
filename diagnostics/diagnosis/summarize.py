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

    if _is_healthy(evidence):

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


def _is_healthy(evidence: Evidence):
    """
    Determine whether every diagnostic reports a healthy status.

    DiagnosticResult.success is intentionally ignored.
    That field indicates whether the diagnostic itself completed,
    not whether the system being diagnosed is healthy.
    """

    for result in evidence.all_results():

        if result.status not in HEALTHY_STATUSES:

            return False

    return True