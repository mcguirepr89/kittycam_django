from dataclasses import dataclass

from diagnostics.engine import DiagnosticResult


@dataclass(slots=True)
class Evidence:
    """
    Normalized view of all DiagnosticResults.

    This class allows diagnosis rules to work against a single,
    consistent interface instead of repeatedly searching a list
    of DiagnosticResult objects.
    """

    results: dict[str, DiagnosticResult]

    @classmethod
    def from_results(cls, diagnostics: list[DiagnosticResult]):
        return cls(
            results={
                result.name: result
                for result in diagnostics
            }
        )

    def get(self, name: str) -> DiagnosticResult | None:
        """
        Return the DiagnosticResult for the given diagnostic.
        """

        return self.results.get(name)

    def status(self, name: str) -> str | None:
        """
        Return the status for a diagnostic.
        """

        result = self.get(name)

        if result is None:
            return None

        return result.status

    def has_status(self, name: str, status: str) -> bool:
        """
        Convenience helper.
        """

        return self.status(name) == status

    def all_results(self):
        return self.results.values()