"""Ask both local models every request and save their raw answers. Nothing is scored here.

  python run_models.py                 both models, dev_v1.json
  python run_models.py qwen2.5:1.5b    one model
Then run: python score.py
Saved answers are evidence, so an existing raw file is never overwritten.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from src.machine import hardware, peak_memory, power
from src.models import MODELS, OPTIONS, PROMPT, call, generate, unload

ROOT = Path(__file__).parent
CASES = "dev_v1.json"


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def raw_path(model, cases=CASES):
    return ROOT / "outputs" / f"raw_{model.replace(':', '-')}_{cases}"


def details(model):
    """Exact version of the model, so that the run can be repeated."""
    found = next((m for m in call("tags")["models"] if m["name"] == model), None)
    if found is None:
        sys.exit(f"{model} is not installed. Run: ollama pull {model}")
    return {"name": model, "digest": found["digest"], "size_bytes": found["size"],
            "parameters": found["details"]["parameter_size"],
            "quantization": found["details"]["quantization_level"]}


def run(model, cases, directory):
    path = raw_path(model)
    if path.exists():
        sys.exit(f"{path.relative_to(ROOT)} already exists and is kept as evidence. Nothing was run.")
    info = details(model)
    for name in MODELS:
        unload(name)          # one model in memory at a time, and a true cold start
    time.sleep(3)
    now = lambda: datetime.now().astimezone().isoformat(timespec="seconds")
    machine, power_start = hardware(), power()
    started = now()
    results, memory = [], None
    for number, case in enumerate(cases["cases"], 1):
        start = time.perf_counter()
        reply = generate(model, case["request"], directory)
        seconds = time.perf_counter() - start
        results.append({"id": case["id"], "request": case["request"], "raw": reply["response"],
                        "seconds": round(seconds, 3),
                        "load_seconds": round(reply.get("load_duration", 0) / 1e9, 3),
                        "output_tokens": reply.get("eval_count"),
                        "stopped_because": reply.get("done_reason")})
        if memory is None:
            memory = next((m["size"] for m in call("ps")["models"] if m["name"] == model), None)
        print(f"{number:>2}/{len(cases['cases'])}  {case['id']:<24} {seconds:6.1f} s")
    finished, power_end, peak = now(), power(), peak_memory()
    unload(model)
    output = {"model": info, "ollama_version": call("version")["version"],
              "started": started, "finished": finished,
              "hardware": machine, "power_start": power_start, "power_end": power_end,
              "peak_memory": peak,
              "options": OPTIONS, "prompt_template": PROMPT, "cases_version": cases["version"],
              "directory_version": directory["version"], "loaded_memory_bytes": memory,
              "results": results}
    path.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {path.relative_to(ROOT)}\n")


def main():
    chosen = sys.argv[1:] or MODELS
    for model in chosen:
        if model not in MODELS:
            sys.exit(f"Unknown model {model}. Choose from: {', '.join(MODELS)}")
    cases, directory = load(CASES), load("directory.json")
    for model in chosen:
        print(f"== {model} ==")
        run(model, cases, directory)


if __name__ == "__main__":
    main()
