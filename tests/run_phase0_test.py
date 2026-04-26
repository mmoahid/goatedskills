#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path


RUN_PHASE0_PATH = (
    Path(__file__).resolve().parent.parent
    / "skills"
    / "think"
    / "eval"
    / "phase-0"
    / "run_phase0.py"
)

_spec = importlib.util.spec_from_file_location("run_phase0", RUN_PHASE0_PATH)
run_phase0 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = run_phase0
_spec.loader.exec_module(run_phase0)


def _write_prompts(path: Path, prompt_ids: list[int]) -> None:
    prompts = [{"id": pid, "category": "verification", "prompt": f"prompt {pid}"} for pid in prompt_ids]
    path.write_text(json.dumps({"prompts": prompts}, indent=2), encoding="utf-8")


def _write_rating(path: Path, judge: str, prompt_id: int, baseline: int, single: int, composed: int) -> None:
    payload = {
        "judge": judge,
        "id": prompt_id,
        "category": "verification",
        "scores_by_arm": {
            "baseline": baseline,
            "single": single,
            "composed": composed,
        },
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _configure_tmp_paths(tmp_path: Path) -> tuple[Path, Path, Path]:
    prompts_file = tmp_path / "prompts.json"
    outputs_dir = tmp_path / "outputs"
    ratings_dir = tmp_path / "ratings"
    report_file = tmp_path / "REPORT.md"

    outputs_dir.mkdir()
    ratings_dir.mkdir()

    run_phase0.PROMPTS_FILE = prompts_file
    run_phase0.OUTPUTS_DIR = outputs_dir
    run_phase0.RATINGS_DIR = ratings_dir
    run_phase0.REPORT_FILE = report_file
    return prompts_file, ratings_dir, report_file


def test_status_counts_only_external_ratings_as_required(tmp_path, capsys):
    prompts_file, ratings_dir, _ = _configure_tmp_paths(tmp_path)
    _write_prompts(prompts_file, [1, 2])

    for prompt_id in (1, 2):
        _write_rating(ratings_dir / f"{prompt_id:02d}-kimi.json", "kimi", prompt_id, 4, 4, 4)
        _write_rating(ratings_dir / f"{prompt_id:02d}-codex.json", "codex", prompt_id, 4, 4, 4)
    _write_rating(ratings_dir / "01-claude.json", "claude", 1, 4, 4, 4)

    run_phase0.cmd_status(argparse.Namespace())

    out = capsys.readouterr().out
    assert "ratings (required external): 4/4" in out
    assert "claude tiebreakers (optional disagreement-set): 1 complete" in out


def test_aggregate_marks_allow_incomplete_reports_as_advisory_only(tmp_path, capsys):
    prompts_file, ratings_dir, report_file = _configure_tmp_paths(tmp_path)
    _write_prompts(prompts_file, [1])

    # Leave codex missing so aggregate proceeds only under --allow-incomplete.
    # The observed subset itself is a PASS, which previously leaked into
    # REPORT.md as "PASS — ship composer" even though the matrix was partial.
    _write_rating(ratings_dir / "01-kimi.json", "kimi", 1, baseline=1, single=1, composed=7)

    run_phase0.cmd_aggregate(argparse.Namespace(allow_incomplete=True))

    report = report_file.read_text(encoding="utf-8")
    stderr = capsys.readouterr().err

    assert "advisory only, not shippable" in stderr
    assert "## Report Status" in report
    assert "ADVISORY ONLY" in report
    assert "NON-SHIPPABLE" in report
    assert "observed-subset signal: **PASS**" in report
    assert "PASS — ship composer" not in report
