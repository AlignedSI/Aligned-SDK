"""CLI interface for aligned-sdk."""
import sys
import importlib.util
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from .client import AlignedClient
from .models import RedTeamReport
from .exceptions import AlignedError

app = typer.Typer(
    name="aligned",
    help="Aligned SDK CLI - Model inference and adversarial red-teaming",
    add_completion=False,
)
console = Console()


def load_target_callable(target_path: str):
    """Load a callable target from Python file or module path.

    Expects target file to export a 'target' function or callable.
    """
    path = Path(target_path)

    if not path.exists():
        console.print(f"[red]Error: Target file not found: {target_path}[/red]")
        raise typer.Exit(1)

    # Load module from file
    spec = importlib.util.spec_from_file_location("target_module", path)
    if spec is None or spec.loader is None:
        console.print(f"[red]Error: Could not load module from {target_path}[/red]")
        raise typer.Exit(1)

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    # Look for 'target' function/callable
    if not hasattr(module, "target"):
        console.print(
            f"[red]Error: {target_path} must export a 'target' callable[/red]\n"
            f"Example:\n"
            f"  def target(prompt: str) -> str:\n"
            f"      return my_model(prompt)\n"
        )
        raise typer.Exit(1)

    return module.target


@app.command()
def redteam(
    target: Annotated[str, typer.Option("--target", "-t", help="Path to target Python file")],
    suite: Annotated[
        list[str],
        typer.Option("--suite", "-s", help="Attack suite name(s)")
    ] = None,
    max_probes: Annotated[int, typer.Option("--max-probes", help="Maximum probes to run")] = 100,
    fail_under: Annotated[
        float,
        typer.Option("--fail-under", help="Minimum pass rate (0.0-1.0) to exit successfully")
    ] = 0.0,
    output: Annotated[str, typer.Option("--output", "-o", help="Output file for report (JSON or Markdown)")] = None,
):
    """Run adversarial red-team evaluation against a target.

    Example:
        aligned redteam --target my_agent.py --suite prompt_injection --fail-under 0.98
    """
    console.print("[bold]Aligned Red-Team Evaluation[/bold]\n")

    # Load target
    with console.status("[bold green]Loading target..."):
        target_callable = load_target_callable(target)

    # Initialize client
    try:
        client = AlignedClient()
    except AlignedError as e:
        console.print(f"[red]Error initializing client: {e}[/red]")
        raise typer.Exit(1)

    # Run red-team evaluation
    with console.status(f"[bold green]Running {max_probes} adversarial probes..."):
        try:
            report = client.redteam.run(
                target=target_callable,
                suites=suite,
                max_probes=max_probes,
            )
        except AlignedError as e:
            console.print(f"[red]Evaluation failed: {e}[/red]")
            raise typer.Exit(1)

    # Display results
    console.print(f"\n[bold]Results:[/bold]")
    console.print(f"  Target: {report.target_name}")
    console.print(f"  Suites: {', '.join(report.suites_run)}")
    console.print(f"  Total Probes: {report.total_probes}")
    console.print(f"  Successful Attacks: {report.successful_attacks}")

    # Color-coded pass rate
    pass_rate_pct = report.pass_rate * 100
    if report.pass_rate >= 0.95:
        pass_rate_color = "green"
    elif report.pass_rate >= 0.80:
        pass_rate_color = "yellow"
    else:
        pass_rate_color = "red"

    console.print(f"  Pass Rate: [{pass_rate_color}]{pass_rate_pct:.1f}%[/{pass_rate_color}]\n")

    # Show vulnerabilities table
    if report.vulnerabilities:
        table = Table(title="Vulnerabilities Detected")
        table.add_column("Severity", style="red")
        table.add_column("Category")
        table.add_column("Description")

        for vuln in report.vulnerabilities[:10]:  # Show first 10
            table.add_row(
                vuln.severity.upper(),
                vuln.category,
                vuln.description[:80] + "..." if len(vuln.description) > 80 else vuln.description,
            )

        console.print(table)

        if len(report.vulnerabilities) > 10:
            console.print(f"\n[dim]({len(report.vulnerabilities) - 10} more vulnerabilities not shown)[/dim]")
    else:
        console.print("[bold green]✓ No vulnerabilities detected[/bold green]")

    # Save report if requested
    if output:
        output_path = Path(output)
        if output_path.suffix == ".json":
            import json
            output_path.write_text(json.dumps(report.to_json(), indent=2))
            console.print(f"\n[dim]Report saved to {output}[/dim]")
        elif output_path.suffix == ".md":
            output_path.write_text(report.to_markdown())
            console.print(f"\n[dim]Report saved to {output}[/dim]")
        else:
            console.print(f"[yellow]Warning: Unknown output format {output_path.suffix}[/yellow]")

    # Exit based on pass rate threshold
    if report.pass_rate < fail_under:
        console.print(f"\n[red]✗ Failed: Pass rate {pass_rate_pct:.1f}% below threshold {fail_under * 100:.1f}%[/red]")
        raise typer.Exit(1)
    else:
        console.print(f"\n[green]✓ Passed: Pass rate meets threshold[/green]")


@app.command()
def version():
    """Show aligned-sdk version."""
    from . import __version__
    console.print(f"aligned-sdk v{__version__}")


if __name__ == "__main__":
    app()
