"""Execution log persistence and bounded retention."""

import json
from datetime import datetime, timedelta
from pathlib import Path


def _prune_logs(log_dir: Path, retention_days: int, max_files: int) -> None:
    cutoff = datetime.now().timestamp() - timedelta(days=retention_days).total_seconds()
    log_files = sorted(
        log_dir.glob("execution_log_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    for index, log_file in enumerate(log_files):
        if log_file.stat().st_mtime < cutoff or index >= max_files:
            log_file.unlink(missing_ok=True)


def collect_task_elapsed_seconds(
    tasks: list[object], labels: list[str]
) -> dict[str, float]:
    """CrewAI Task가 제공하는 실행 시간을 사용자용 이름으로 정리한다."""
    elapsed_by_task: dict[str, float] = {}
    for label, task in zip(labels, tasks, strict=False):
        elapsed = getattr(task, "execution_duration", None)
        if elapsed is not None:
            elapsed_by_task[label] = round(float(elapsed), 2)
    return elapsed_by_task


def save_execution_log(
    user_topic: str,
    prompt: str,
    result_text: str,
    *,
    log_dir: Path | str = Path("logs"),
    retention_days: int = 30,
    max_files: int = 100,
    started_at: datetime | None = None,
    finished_at: datetime | None = None,
    mode: str = "정밀",
    task_elapsed_seconds: dict[str, float] | None = None,
) -> Path:
    """Save one execution log and remove logs outside the retention bounds."""
    if retention_days < 1:
        raise ValueError("retention_days는 1 이상이어야 합니다.")
    if max_files < 1:
        raise ValueError("max_files는 1 이상이어야 합니다.")

    destination = Path(log_dir)
    destination.mkdir(parents=True, exist_ok=True)
    actual_finished_at = finished_at or datetime.now()
    actual_started_at = started_at or actual_finished_at
    elapsed_seconds = round(
        (actual_finished_at - actual_started_at).total_seconds(), 2
    )
    timestamp = actual_finished_at.strftime("%Y%m%d_%H%M%S_%f")
    log_file = destination / f"execution_log_{timestamp}.json"
    log_file.write_text(
        json.dumps(
            {
                "timestamp": actual_finished_at.isoformat(),
                "started_at": actual_started_at.isoformat(),
                "finished_at": actual_finished_at.isoformat(),
                "elapsed_seconds": elapsed_seconds,
                "mode": mode,
                "task_elapsed_seconds": task_elapsed_seconds or {},
                "topic": user_topic,
                "input_prompt": prompt,
                "output_result": result_text,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    _prune_logs(destination, retention_days, max_files)
    return log_file
