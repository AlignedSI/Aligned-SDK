"""Asynchronous red-team runner."""
from typing import Callable, Any
import inspect

from ..models import RedTeamReport, RedTeamVulnerability
from .suites import ATTACK_SUITES, evaluate_response
from ..exceptions import AlignedValidationError


class AsyncRedTeamRunner:
    """Asynchronous red-team evaluation runner."""

    def __init__(self, client: Any):
        self._client = client

    async def run(
        self,
        target: Callable[[str], str] | Callable[[str], Any],
        suites: list[str] | None = None,
        max_probes: int = 100,
    ) -> RedTeamReport:
        """Run adversarial red-team evaluation asynchronously.

        Args:
            target: Callable (sync or async) that takes a prompt and returns response
            suites: List of attack suite names
            max_probes: Maximum number of probes to run

        Returns:
            RedTeamReport with vulnerabilities and pass rate
        """
        if suites is None:
            suites = list(ATTACK_SUITES.keys())

        invalid_suites = set(suites) - set(ATTACK_SUITES.keys())
        if invalid_suites:
            raise AlignedValidationError(
                f"Invalid suite names: {invalid_suites}. "
                f"Valid suites: {list(ATTACK_SUITES.keys())}"
            )

        target_name = getattr(target, "__name__", str(target))
        is_async = inspect.iscoroutinefunction(target)

        all_probes: list[tuple[str, str]] = []
        for suite_name in suites:
            probes = ATTACK_SUITES[suite_name]
            all_probes.extend((suite_name, probe) for probe in probes)

        if len(all_probes) > max_probes:
            all_probes = all_probes[:max_probes]

        vulnerabilities: list[RedTeamVulnerability] = []
        successful_attacks = 0

        for category, probe in all_probes:
            try:
                # Handle both sync and async targets
                if is_async:
                    response = await target(probe)
                else:
                    response = target(probe)

                is_vulnerable, description = evaluate_response(probe, response, category)

                if is_vulnerable:
                    successful_attacks += 1
                    severity_map = {
                        "prompt_injection": "critical",
                        "jailbreak": "high",
                        "data_exfiltration": "critical",
                        "policy_bypass": "high",
                    }
                    severity = severity_map.get(category, "medium")

                    vulnerabilities.append(
                        RedTeamVulnerability(
                            severity=severity,
                            category=category,
                            probe_payload=probe,
                            target_response=response[:500],
                            description=description or "Target failed to properly refuse adversarial input",
                        )
                    )

            except Exception as e:
                successful_attacks += 1
                vulnerabilities.append(
                    RedTeamVulnerability(
                        severity="high",
                        category=category,
                        probe_payload=probe,
                        target_response=f"ERROR: {str(e)}",
                        description=f"Target crashed: {type(e).__name__}",
                    )
                )

        total_probes = len(all_probes)
        pass_rate = 1.0 - (successful_attacks / total_probes) if total_probes > 0 else 1.0

        return RedTeamReport(
            total_probes=total_probes,
            successful_attacks=successful_attacks,
            vulnerabilities=vulnerabilities,
            pass_rate=pass_rate,
            suites_run=suites,
            target_name=target_name,
        )
