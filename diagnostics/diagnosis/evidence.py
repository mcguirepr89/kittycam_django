from dataclasses import dataclass

from diagnostics.engine import DiagnosticResult

HEALTHY_STATUSES = {
    "reachable",
    "healthy",
}

@dataclass(slots=True)
class Evidence:
    """
    Normalized view of all DiagnosticResults.

    Diagnosis rules should query this object rather than
    searching lists of DiagnosticResult objects directly.
    """

    results: dict[str, DiagnosticResult]

    @classmethod
    def from_results(
        cls,
        diagnostics: list[DiagnosticResult],
    ):
        return cls(
            results={
                result.name: result
                for result in diagnostics
            }
        )

    def get(self, name: str) -> DiagnosticResult | None:
        """
        Return a DiagnosticResult by diagnostic name.
        """

        return self.results.get(name)

    def exists(self, name: str) -> bool:
        """
        True if the diagnostic exists.
        """

        return name in self.results

    def status(self, name: str) -> str | None:
        """
        Return the diagnostic status.
        """

        result = self.get(name)

        if result is None:
            return None

        return result.status

    def summary(self, name: str) -> str | None:
        """
        Return the diagnostic summary.
        """

        result = self.get(name)

        if result is None:
            return None

        return result.summary

    def metadata(self, name: str) -> dict:
        """
        Return diagnostic metadata.

        Returns an empty dict if unavailable.
        """

        result = self.get(name)

        if result is None:
            return {}

        return result.metadata

    def success(self, name: str) -> bool | None:
        """
        Return whether the diagnostic itself succeeded.
        """

        result = self.get(name)

        if result is None:
            return None

        return result.success

    def has_status(
        self,
        name: str,
        *statuses: str,
    ) -> bool:
        """
        True if the diagnostic status matches any
        supplied status.
        """

        return self.status(name) in statuses

    def has_metadata(
        self,
        name: str,
        key: str,
    ) -> bool:

        return key in self.metadata(name)

    def metadata_value(
        self,
        name: str,
        key: str,
        default=None,
    ):

        return self.metadata(name).get(key, default)

    def is_healthy(self):

        return all(
            result.status in HEALTHY_STATUSES
            for result in self.results.values()
        )

    def result(self, name: str) -> DiagnosticResult | None:
        return self.get(name)

    def all_results(self):
        return self.results.values()