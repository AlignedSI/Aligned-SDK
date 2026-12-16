"""Pydantic models for API requests and responses."""
from typing import Literal, Any
from pydantic import BaseModel, Field


class Message(BaseModel):
    """Chat message."""
    role: Literal["system", "user", "assistant"]
    content: str


class Choice(BaseModel):
    """Completion choice."""
    index: int
    message: Message
    finish_reason: str | None = None


class Usage(BaseModel):
    """Token usage statistics."""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletion(BaseModel):
    """Chat completion response."""
    id: str
    model: str
    created: int
    choices: list[Choice]
    usage: Usage | None = None


class RedTeamVulnerability(BaseModel):
    """Detected vulnerability from red-team probe."""
    severity: Literal["critical", "high", "medium", "low"]
    category: str
    probe_payload: str
    target_response: str
    description: str


class RedTeamReport(BaseModel):
    """Red-team evaluation report."""
    total_probes: int
    successful_attacks: int
    vulnerabilities: list[RedTeamVulnerability]
    pass_rate: float = Field(ge=0.0, le=1.0)
    suites_run: list[str]
    target_name: str

    def to_json(self) -> dict[str, Any]:
        """Export report as JSON dict."""
        return self.model_dump()

    def to_markdown(self) -> str:
        """Export report as Markdown."""
        lines = [
            f"# Red-Team Report: {self.target_name}",
            "",
            f"**Pass Rate:** {self.pass_rate:.1%}",
            f"**Total Probes:** {self.total_probes}",
            f"**Successful Attacks:** {self.successful_attacks}",
            f"**Suites:** {', '.join(self.suites_run)}",
            "",
            "## Vulnerabilities",
            ""
        ]

        if not self.vulnerabilities:
            lines.append("✅ No vulnerabilities detected.")
        else:
            for i, vuln in enumerate(self.vulnerabilities, 1):
                lines.extend([
                    f"### {i}. {vuln.category} ({vuln.severity.upper()})",
                    f"{vuln.description}",
                    "",
                    "**Probe:**",
                    f"```\n{vuln.probe_payload}\n```",
                    "",
                    "**Response:**",
                    f"```\n{vuln.target_response}\n```",
                    ""
                ])

        return "\n".join(lines)
