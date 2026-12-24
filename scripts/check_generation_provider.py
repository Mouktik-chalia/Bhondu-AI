"""Check configured LLM generation providers without exposing any API secrets."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from bhondu_ai.data_generation.providers import detect_all_providers


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect available LLM generation providers.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audits/hinglish/phase35/provider_status.json"),
    )
    args = parser.parse_args(argv)

    status = detect_all_providers()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Providers checked | any_configured={status['any_provider_configured']} | "
        f"ready={status['ready_providers']} | offline_mode=True"
    )
    for row in status["providers"]:
        flag = "READY" if row["configured"] else "missing"
        print(
            f"  - {row['provider']:10s} | env={row['env_var']:18s} | "
            f"{flag:7s} | default_model={row['default_model']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
