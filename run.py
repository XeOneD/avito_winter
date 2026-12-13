"""Запуск тех же ячеек, что и в Jupyter, из терминала."""
import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def notebook(number, skip_tag=None):
    path, = (ROOT / "notebooks").glob(f"{number}_*.ipynb")
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    scope = {"__name__": "__main__"}
    for i, cell in enumerate(cells, start=1):
        if cell["cell_type"] != "code" or skip_tag in cell["metadata"].get("tags", []):
            continue
        code = "".join(cell["source"])
        exec(compile(code, f"{path.name}, ячейка {i}", "exec"), scope)
    return scope

if __name__ == "__main__":
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["eda", "train", "validate", "predict"])
    parser.add_argument("--model", type=Path, help="Каталог с model.safetensors и токенизатором")
    parser.add_argument("--replay", type=Path, help="Повторная оценка сохранённых прогнозов на cal и val")
    args = parser.parse_args()
    if args.model:
        os.environ["AVITO_MODEL_DIR"] = str(args.model.resolve())
    if args.replay:
        if args.step != "validate":
            parser.error("--replay доступен только для validate")
        os.environ["AVITO_REPLAY"] = str(args.replay.resolve())
    notebook({"eda": "00", "train": "10", "validate": "11", "predict": "15"}[args.step])
