"""Rescore a full run with optional later reruns. Replay every selected tool reply."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from glimpse_metrics import CASES, GlimpseReplay, check


def rescore(paths):
    cases = {case["id"]: case for case in CASES}
    results = {}
    profile = None
    for path in paths:
        with path.open() as stream:
            run = json.loads(next(stream))["run"]
            identity = {k: run[k] for k in
                        ("model", "repeat", "tools", "skills", "system", "temperature", "max_tokens")}
            if profile is not None and identity != profile:
                raise ValueError("Incompatible model, trials, tools, skills or sampling settings")
            profile = identity
            for line in stream:
                row = json.loads(line)
                results[row["case"], row["trial"]] = row
    expected = {(key, trial) for key in cases for trial in range(1, profile["repeat"] + 1)}
    if set(results) != expected:
        raise ValueError("Expected a complete suite")
    output = []
    for (key, trial), row in results.items():
        case = cases[key]
        env = GlimpseReplay(case.get("world", "normal"), "operations")
        for event in row["trace"]:
            if "arguments" in event:
                env.call(event["tool"], event["arguments"])
            elif event.get("error") == "Invalid JSON arguments":
                env.trace.append(event)
            else:
                raise ValueError("Unrecognized tool event")
        if env.trace != row["trace"]:
            raise ValueError(f"Changed tool response for {key} trial {trial}; rerun the case")
        flags = check(case, row.get("answer", ""), env)["flags"]
        if "error" in row:
            flags.append(row["error"])
        output.append({"case": key, "trial": trial, "flags": flags})
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+", help="Full run followed by any newer reruns")
    for result in rescore(parser.parse_args().paths):
        print(json.dumps(result))
