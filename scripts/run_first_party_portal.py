"""Run the local-only first-party portal. Never expose this listener publicly."""
# ruff: noqa
from pathlib import Path
from bhondu_ai.data.portal import serve

if __name__ == "__main__":
    serve(Path(__file__).resolve().parents[1] / "data/first_party_corpus")
