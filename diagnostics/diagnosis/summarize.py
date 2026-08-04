from diagnostics.diagnosis.evidence import Evidence
from diagnostics.diagnosis.rules import RULES


def summarize(results):
    """
    Convert DiagnosticResults into a user-facing Diagnosis.
    """

    evidence = Evidence.from_results(results)

    for rule in RULES:

        diagnosis = rule.diagnose(evidence)

        if diagnosis is not None:
            return diagnosis

    #
    # This should never happen because the final rule always
    # returns a Diagnosis.
    #
    raise RuntimeError(
        "No diagnosis rule matched the available evidence."
    )