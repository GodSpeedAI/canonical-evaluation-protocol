"""Local optional calibration CLI."""
from pathlib import Path

import typer

from cep.calibration.contracts import Dataset

app = typer.Typer(no_args_is_help=True, help="Empirical capability calibration (RFC-0001).")


@app.command("fit")
def fit(input_path: Path, output: Path) -> None:
    """Fit a normalized JSON dataset and write a versioned report."""
    try:
        from cep.calibration.estimator import calibrate
    except ImportError as exc:
        typer.echo("Install the optional calibration dependencies (cep[calibration]).", err=True)
        raise typer.Exit(2) from exc
    try:
        dataset = Dataset.model_validate_json(input_path.read_text(encoding="utf-8"))
        report = calibrate(dataset)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report.model_dump_json(indent=2)+"\n", encoding="utf-8")
    except (ValueError, OSError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc
    typer.echo(f"{report.disposition}: {output}")
