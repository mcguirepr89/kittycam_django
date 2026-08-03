from diagnostics.diagnosis import Diagnosis


#
# Statuses that represent a healthy system.
#
HEALTHY_STATUSES = {
    "reachable",
    "healthy",
}


def summarize(results):
    """
    Convert DiagnosticResults into a user-facing Diagnosis.

    This first implementation intentionally keeps the logic
    simple. More sophisticated troubleshooting rules will
    be added over time.
    """

    if _is_healthy(results):

        return Diagnosis(
            healthy=True,
            severity="success",
            headline="Camera Online",
            message="Everything appears to be working normally.",
            diagnostics=results,
        )

    #
    # Something is wrong.
    #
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


def _is_healthy(results):
    """
    Determine whether all diagnostics indicate a healthy system.

    Note that DiagnosticResult.success is intentionally ignored.
    That field indicates whether the diagnostic itself completed,
    not whether the system being diagnosed is healthy.
    """

    for result in results:

        if result.status not in HEALTHY_STATUSES:

            return False

    return True