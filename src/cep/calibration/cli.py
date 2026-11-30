"""Local optional calibration CLI."""
from pathlib import Path

import typer

from cep.calibration.contracts import Dataset, Report
from cep.calibration.progression import compare_fixed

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


@app.command("compare-fixed")
def compare_fixed_command(before: Path, after: Path, before_subject: str, after_subject: str,
                          output: Path, elapsed: float | None = None, time_unit: str | None = None) -> None:
    """Compare scores on the same explicitly fixed scale."""
    try:
        a = Report.model_validate_json(before.read_text(encoding="utf-8"))
        b = Report.model_validate_json(after.read_text(encoding="utf-8"))
        result = compare_fixed(a, b, before_subject, after_subject, elapsed=elapsed, time_unit=time_unit)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(result.model_dump_json(indent=2)+"\n", encoding="utf-8")
    except (ValueError, OSError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc
    typer.echo(f"{result.disposition}: {output}")


@app.command("project-benchmark")
def project_benchmark(input_path: Path, output: Path) -> None:
    """Project a JSON object containing a benchmark result and campaign manifest."""
    import json
    from cep.calibration.adapters import BenchmarkManifest, BenchmarkResult, benchmark_observation
    try:
        raw = json.loads(input_path.read_text(encoding="utf-8"))
        row = benchmark_observation(BenchmarkResult.model_validate(raw["result"]),
                                    BenchmarkManifest.model_validate(raw["manifest"]))
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(row.model_dump_json(indent=2)+"\n", encoding="utf-8")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc


@app.command("predict")
def predict_command(report_path: Path, request_path: Path, output: Path) -> None:
    """Evaluate a supported configuration and difficulty using a fitted report."""
    from cep.calibration.prediction import PredictionInput, predict
    try:
        report = Report.model_validate_json(report_path.read_text(encoding="utf-8"))
        request = PredictionInput.model_validate_json(request_path.read_text(encoding="utf-8"))
        result = predict(report, request)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(result.model_dump_json(indent=2)+"\n", encoding="utf-8")
    except (ValueError, OSError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc
    typer.echo(f"{result.disposition}: {output}")
