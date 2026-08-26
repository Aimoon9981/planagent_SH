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


def save_execution_log(
    user_topic: str,
    prompt: str,
    result_text: str,
    *,
    log_dir: Path | str = Path("logs"),
    retention_days: int = 30,
    max_files: int = 100,
) -> Path:
    """Save one execution log and remove logs outside the retention bounds."""
    if retention_days < 1:
        raise ValueError("retention_days는 1 이상이어야 합니다.")
    if max_files < 1:
        raise ValueError("max_files는 1 이상이어야 합니다.")

    destination = Path(log_dir)
    destination.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    log_file = destination / f"execution_log_{timestamp}.json"
    log_file.write_text(
        json.dumps(
            {
                "timestamp": datetime.now().isoformat(),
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
