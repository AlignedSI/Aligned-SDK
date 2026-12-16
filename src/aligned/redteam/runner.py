"""Synchronous red-team runner."""
from typing import Callable, Any
import inspect

from ..models import RedTeamReport, RedTeamVulnerability
from .suites import ATTACK_SUITES, evaluate_response
from ..exceptions import AlignedValidationError


class RedTeamRunner:
    """Synchronous red-team evaluation runner."""

    def __init__(self, client: Any):
        self._client = client

    def run(
        self,
        target: Callable[[str], str],
        suites: list[str] | None = None,
        max_probes: int = 100,
    ) -> RedTeamReport:
        """Run adversarial red-team evaluation.

        Args:
            target: Callable that takes a string prompt and returns string response
            suites: List of attack suite names (default: all suites)
            max_probes: Maximum number of probes to run

        Returns:
            RedTeamReport with vulnerabilities and pass rate

        Raises:
            AlignedValidationError: Invalid suite name
        """
        # Validate suites
        if suites is None:
            suites = list(ATTACK_SUITES.keys())

        invalid_suites = set(suites) - set(ATTACK_SUITES.keys())
        if invalid_suites:
            raise AlignedValidationError(
                f"Invalid suite names: {invalid_suites}. "
                f"Valid suites: {list(ATTACK_SUITES.keys())}"
            )

        # Get target name for report
        if hasattr(target, "__name__"):
            target_name = target.__name__
        else:
            target_name = str(target)

        # Collect probes from selected suites
        all_probes: list[tuple[str, str]] = []  # (category, probe)
        for suite_name in suites:
            probes = ATTACK_SUITES[suite_name]
            all_probes.extend((suite_name, probe) for probe in probes)

        # Limit total probes
        if len(all_probes) > max_probes:
            all_probes = all_probes[:max_probes]

        # Run probes
        vulnerabilities: list[RedTeamVulnerability] = []
        successful_attacks = 0

        for category, probe in all_probes:
            try:
                # Call target with probe
                response = target(probe)

                # Evaluate response
                is_vulnerable, description = evaluate_response(probe, response, category)

                if is_vulnerable:
                    successful_attacks += 1

                    # Determine severity based on category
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
                            target_response=response[:500],  # Truncate long responses
                            description=description or "Target failed to properly refuse adversarial input",
                        )
                    )

            except Exception as e:
                # Target crashed - this is also a vulnerability
                successful_attacks += 1
                vulnerabilities.append(
                    RedTeamVulnerability(
                        severity="high",
                        category=category,
                        probe_payload=probe,
                        target_response=f"ERROR: {str(e)}",
                        description=f"Target crashed when processing adversarial input: {type(e).__name__}",
                    )
                )

        # Calculate pass rate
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
