from dataclasses import asdict, dataclass, field

from diagnostics.engine import DiagnosticResult


@dataclass(slots=True)
class Diagnosis:
    """
    A user-facing interpretation of one or more DiagnosticResults.

    Unlike DiagnosticResult, which describes a single diagnostic,
    Diagnosis summarizes the overall health of the camera for
    presentation in the UI.
    """

    #
    # Is the overall system considered healthy?
    #
    healthy: bool

    #
    # UI severity.
    #
    # Typical values:
    #
    #   success
    #   warning
    #   error
    #
    severity: str

    #
    # Short headline shown to the user.
    #
    headline: str

    #
    # Longer user-facing explanation.
    #
    message: str

    #
    # Supporting evidence.
    #
    diagnostics: list[DiagnosticResult] = field(
        default_factory=list
    )

    def to_dict(self):
        """
        Convert the diagnosis into a JSON-serializable dictionary.
        """

        return asdict(self)