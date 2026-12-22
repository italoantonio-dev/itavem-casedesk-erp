"""Roda a avaliação do classificador sobre o dataset sintético.

Uso (da raiz do repo):  python apps/api/scripts/evaluate.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.evaluation import evaluate  # noqa: E402

if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2))
