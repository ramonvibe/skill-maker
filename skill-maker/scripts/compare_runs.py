#!/usr/bin/env python3
"""Compara duas versões por tarefa, sem tratar repetições como tarefas novas.

Exemplo:
  python3 compare_runs.py resultados.csv --baseline antiga --candidate nova \\
    --min-gain 0.10 --output comparacao.json

Colunas do CSV: task, arm, score (de 0 a 1). Opcionais: critical e error (true ou
false), tokens e seconds. Inclua uma linha para cada execução, até as que falharam.
Use --margin para verificar se a nova versão não piorou além dessa margem.

Códigos de saída: 0 = análise concluída; 1 = versão bloqueada ou comparação
inválida; 2 = erro de uso. Código 0 não significa que a nova versão venceu.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path
from statistics import fmean

MIN_TASKS = 20       # abaixo disso, o resultado é só exploratório
RESAMPLES = 10_000
SEED = 20261130      # fixo, para reproduzir o intervalo
TRUE = {"1", "true", "yes", "sim"}
FALSE = {"", "0", "false", "no", "não", "nao"}


class InputError(Exception):
    pass


def flag(value: str | None, column: str, line: int) -> bool:
    text = (value or "").strip().lower()
    if text in TRUE:
        return True
    if text in FALSE:
        return False
    raise InputError(f"linha {line}: {column} deve ser true ou false")


def number(value: str | None, column: str, line: int, high: float = math.inf) -> float | None:
    text = (value or "").strip()
    if not text:
        return None
    try:
        result = float(text)
    except ValueError:
        raise InputError(f"linha {line}: {column} não é um número: {text}") from None
    if not math.isfinite(result) or not 0 <= result <= high:
        limit = f"entre 0 e {high:g}" if math.isfinite(high) else "maior ou igual a zero"
        raise InputError(f"linha {line}: {column} deve ser {limit}")
    return result


def load(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = {"task", "arm", "score"} - set(reader.fieldnames or [])
        if missing:
            raise InputError(f"faltam colunas: {', '.join(sorted(missing))}")
        for raw in reader:
            line = reader.line_num
            if None in raw:
                raise InputError(f"linha {line}: há mais valores que colunas")
            row = {"task": (raw["task"] or "").strip(), "arm": (raw["arm"] or "").strip(),
                   "score": number(raw["score"], "score", line, 1.0),
                   "error": flag(raw.get("error"), "error", line),
                   "critical": flag(raw.get("critical"), "critical", line),
                   "tokens": number(raw.get("tokens"), "tokens", line),
                   "seconds": number(raw.get("seconds"), "seconds", line)}
            if not row["task"] or not row["arm"]:
                raise InputError(f"linha {line}: task e arm são obrigatórios")
            rows.append(row)
    if not rows:
        raise InputError("o CSV não tem resultados")
    return rows


def interval(values: list[float]) -> list[float] | None:
    """Intervalo percentil de 95%, com reamostragem das tarefas (não das execuções)."""
    if len(values) < 2:
        return None
    rng = random.Random(SEED)
    means = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(RESAMPLES))
    return [means[int(0.025 * RESAMPLES)], means[int(0.975 * RESAMPLES) - 1]]


def analyze(rows: list[dict], baseline: str, candidate: str, min_gain: float, margin: float | None) -> dict:
    arms = {row["arm"] for row in rows}
    for arm in (baseline, candidate):
        if arm not in arms:
            raise InputError(f"a versão {arm} não aparece no CSV; opções: {', '.join(sorted(arms))}")
    used = [row for row in rows if row["arm"] in (baseline, candidate)]
    problems, warnings, tasks = [], [], []
    errors = {arm: sum(r["error"] for r in used if r["arm"] == arm) for arm in (baseline, candidate)}
    if any(errors.values()):
        problems.append(f"execuções com erro técnico: {errors}")
    blank = sum(row["score"] is None and not row["error"] for row in used)
    if blank:
        problems.append(f"execuções sem nota: {blank}")
    for task in sorted({row["task"] for row in used}):
        scored = {arm: [r["score"] for r in used if r["task"] == task and r["arm"] == arm
                        and r["score"] is not None and not r["error"]] for arm in (baseline, candidate)}
        if not scored[baseline] or not scored[candidate]:
            problems.append(f"a tarefa {task} não tem resultados válidos nas duas versões")
            continue
        if len(scored[baseline]) != len(scored[candidate]):
            warnings.append(f"a tarefa {task} tem números diferentes de execuções válidas")
        a, b = fmean(scored[baseline]), fmean(scored[candidate])
        tasks.append({"task": task, "baseline": a, "candidate": b, "difference": b - a,
                      "runs": [len(scored[baseline]), len(scored[candidate])]})
    critical = sorted({r["task"] for r in used if r["arm"] == candidate and r["critical"]})
    baseline_critical = sorted({r["task"] for r in used if r["arm"] == baseline and r["critical"]})

    costs = {}
    for column in ("tokens", "seconds"):
        values = {arm: [r[column] for r in used if r["arm"] == arm] for arm in (baseline, candidate)}
        absent = {arm: sum(v is None for v in vs) for arm, vs in values.items()}
        if any(absent.values()):
            costs[column] = {"available": False, "missing": absent}  # ausente nunca vira zero
            continue
        costs[column] = {"available": True}
        for arm in (baseline, candidate):
            per_task: dict[str, list[float]] = {}
            for row in used:
                if row["arm"] == arm:
                    per_task.setdefault(row["task"], []).append(row[column])
            costs[column][arm] = fmean(fmean(v) for v in per_task.values())

    differences = [task["difference"] for task in tasks]
    mean = fmean(differences) if differences else None
    ci = interval(differences)
    if ci and len(set(differences)) == 1:
        warnings.append("todas as diferenças são iguais; o intervalo não mostra a incerteza real")
    non_inferior = None
    if critical:
        verdict = "bloqueada"
    elif problems:
        verdict = "inválida"
    elif len(tasks) < MIN_TASKS:
        verdict = "exploratória"
    else:
        low, high = ci
        if margin is not None:
            non_inferior = low > -margin
        if high < 0:
            verdict = "piorou"
        elif mean >= min_gain and low > 0:
            verdict = "melhorou"
        elif non_inferior:
            verdict = "não piorou além da margem"
        else:
            verdict = "inconclusiva"
    return {"verdict": verdict, "baseline": baseline, "candidate": candidate, "tasks": len(tasks),
            "mean_difference": mean, "interval_95": ci, "min_gain": min_gain, "margin": margin,
            "non_inferior": non_inferior, "critical_tasks": critical,
            "baseline_critical_tasks": baseline_critical, "errors": errors, "problems": problems,
            "warnings": warnings, "ignored_arms": sorted(arms - {baseline, candidate}),
            "costs": costs, "by_task": tasks,
            "note": "Cada tarefa tem o mesmo peso. O resultado só vale se as tarefas forem independentes, "
                    "representativas e novas."}


def fraction(value: str) -> float:
    result = float(value)
    if not 0 < result <= 1:
        raise argparse.ArgumentTypeError("use um número maior que 0 e até 1")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", type=Path, help="CSV com uma linha por execução")
    parser.add_argument("--baseline", required=True, help="nome da versão de comparação")
    parser.add_argument("--candidate", required=True, help="nome da nova versão")
    parser.add_argument("--min-gain", type=fraction, required=True, help="ganho mínimo útil, definido antes do teste")
    parser.add_argument("--margin", type=fraction, help="maior piora aceitável, definida antes do teste")
    parser.add_argument("--output", type=Path, help="JSON a criar; não sobrescreve")
    args = parser.parse_args()
    if args.baseline == args.candidate:
        parser.error("baseline e candidate precisam ser diferentes")
    try:
        result = analyze(load(args.csv), args.baseline, args.candidate, args.min_gain, args.margin)
        text = json.dumps(result, ensure_ascii=False, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as handle:
                handle.write(text + "\n")
    except (InputError, OSError, UnicodeDecodeError, csv.Error) as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2
    print(text)
    return 1 if result["verdict"] in {"bloqueada", "inválida"} else 0


if __name__ == "__main__":
    sys.exit(main())
