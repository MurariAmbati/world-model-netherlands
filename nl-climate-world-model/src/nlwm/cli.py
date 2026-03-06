"""Command-line interface for NLWM."""

import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(
    name="nlwm",
    help="Netherlands World Model - Climate impact assessment",
    no_args_is_help=True,
)
console = Console()

# Sub-commands
data_app = typer.Typer(help="Data management commands")
app.add_typer(data_app, name="data")


@app.command()
def run(
    scenario: str = typer.Option(..., "--scenario", "-s", help="Scenario ID"),
    config: Path = typer.Option(
        "configs/model/prod.yaml", "--config", "-c", help="Config file"
    ),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output dir"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate without running"),
) -> None:
    """Run the world model for a scenario."""
    from nlwm.core.config import load_config
    from nlwm.orchestration.runner import ModelRunner
    
    console.print(f"[bold blue]NLWM[/bold blue] - Running scenario: {scenario}")
    
    # Load configuration
    cfg = load_config(config, scenario)
    
    if dry_run:
        console.print("[yellow]Dry run mode - validating configuration...[/yellow]")
        console.print(f"  Years: {cfg.time.simulation.start} - {cfg.time.simulation.end}")
        console.print(f"  Modules: {len(cfg.modules.enabled)} enabled")
        return
    
    # Create output directory
    if output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = Path(f"outputs/runs/{timestamp}_{scenario}")
    
    output.mkdir(parents=True, exist_ok=True)
    
    # Run model
    runner = ModelRunner(cfg, output)
    results = runner.run()
    
    console.print(f"[green]✓[/green] Run complete: {output}")


@app.command()
def validate(
    run_dir: Path = typer.Argument(..., help="Run directory to validate"),
) -> None:
    """Validate model run outputs."""
    from nlwm.orchestration.validation import validate_run
    
    console.print(f"Validating run: {run_dir}")
    
    results = validate_run(run_dir)
    
    # Display results
    table = Table(title="Validation Results")
    table.add_column("Check", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Details")
    
    for check in results.checks:
        status = "✓" if check.passed else "✗"
        style = "green" if check.passed else "red"
        table.add_row(check.name, f"[{style}]{status}[/{style}]", check.message)
    
    console.print(table)


@app.command()
def report(
    run_dir: Path = typer.Argument(..., help="Run directory"),
    output: Optional[Path] = typer.Option(None, "--output", "-o"),
    format: str = typer.Option("html", "--format", "-f"),
) -> None:
    """Generate summary report for a model run."""
    console.print(f"Generating {format} report for: {run_dir}")
    
    if output is None:
        output = Path(f"outputs/reports/{run_dir.name}_report.{format}")
    
    # Generate report
    from nlwm.viz.plots import generate_report
    generate_report(run_dir, output, format)
    
    console.print(f"[green]✓[/green] Report saved: {output}")


@data_app.command("fetch")
def data_fetch(
    dataset: str = typer.Option(None, "--dataset", "-d", help="Dataset ID"),
    all_datasets: bool = typer.Option(False, "--all", help="Fetch all datasets"),
    years: str = typer.Option(None, "--years", help="Year range (e.g., 1991:2020)"),
    sample: bool = typer.Option(False, "--sample", help="Fetch sample only"),
) -> None:
    """Fetch data from external sources."""
    console.print("[bold]Fetching data...[/bold]")
    
    if sample:
        console.print("[yellow]Sample mode - fetching minimal data[/yellow]")
    
    if all_datasets:
        console.print("Fetching all registered datasets...")
        # TODO: Implement batch fetch
    elif dataset:
        console.print(f"Fetching dataset: {dataset}")
        
        if years:
            start, end = years.split(":")
            console.print(f"  Years: {start} - {end}")
        
        # TODO: Implement dataset fetch
    else:
        console.print("[red]Specify --dataset or --all[/red]")


@data_app.command("build")
def data_build(
    target: str = typer.Option("processed", "--target", "-t"),
) -> None:
    """Build processed datasets from raw data."""
    console.print(f"Building target: {target}")
    
    # This would typically invoke Snakemake
    import subprocess
    result = subprocess.run(
        ["snakemake", "--cores", "4", target],
        cwd="pipelines",
        capture_output=True,
        text=True,
    )
    
    if result.returncode == 0:
        console.print(f"[green]✓[/green] Build complete")
    else:
        console.print(f"[red]Build failed[/red]")
        console.print(result.stderr)


@data_app.command("list")
def data_list() -> None:
    """List registered datasets."""
    from nlwm.core.registry import load_dataset_registry
    
    datasets = load_dataset_registry()
    
    table = Table(title="Registered Datasets")
    table.add_column("ID", style="cyan")
    table.add_column("Title")
    table.add_column("Provider")
    table.add_column("License")
    
    for ds_id, ds in datasets.items():
        table.add_row(
            ds_id,
            ds.title[:40] + "..." if len(ds.title) > 40 else ds.title,
            ds.provider.name if ds.provider else "N/A",
            ds.license_id or "N/A",
        )
    
    console.print(table)


@app.command()
def info() -> None:
    """Show NLWM information."""
    from nlwm import __version__
    
    console.print(f"""
[bold blue]Netherlands World Model (NLWM)[/bold blue]
Version: {__version__}

A modular integrated assessment model connecting:
  • Climate & Atmosphere
  • Water & Delta
  • Land Use & Ecosystems
  • Energy
  • Transport
  • Built Environment
  • Agriculture & Food
  • Industry & Economy
  • Health & Social
  • Governance & Finance

Run 'nlwm --help' for available commands.
    """)


def main() -> None:
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
