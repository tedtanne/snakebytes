"""Run every SnakeByte and write RESULTS.md.

    python run_all.py            # everything that can run offline
    python run_all.py 07 21      # just these

Plots go to PNG/HTML files (matplotlib's Agg backend, no windows).
A few runs feed the debugger its commands on stdin, or shrink a sampler
that would need gigabytes; those are listed in SMOKE below and in RESULTS.md.
"""
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).parent

# (folder, script, stdin, substitutions for a smaller smoke run, note)
RUNS = [
    ("01-pyforest", "snakebyte01.py", None, {}, ""),
    ("02-comparisons-and-equality", "snakebyte02.py", None, {}, ""),
    ("03-getting-strung-out", "snakebyte03.py", None, {}, ""),
    ("04-random-and-pseudorandom", "snakebyte04.py", None, {}, ""),
    ("05-range", "snakebyte05.py", None, {}, ""),
    ("06-algorithm-complexity", "snakebyte06.py", None, {}, ""),
    ("07-pandas", "snakebyte07.py", None, {}, ""),
    ("08-intro-to-mito", "snakebyte08.py", None, {}, ""),
    ("09-xkcd-plots", "snakebyte09.py", None, {}, ""),
    ("10-module-packages", "snakebyte10.py", None, {}, ""),
    ("11-linear-algebra", "snakebyte11.py", None, {}, ""),
    ("12-dabl", "snakebyte12.py", None, {}, ""),
    ("13-describe", "snakebyte13.py", None, {}, ""),
    ("14-philosophical-frameworks", "snakebyte14.py", None, {}, ""),
    ("15a-fourier-transforms", "snakebyte15a.py", None, {}, ""),
    ("15b-debugging-with-pdb", "example.py", "session.txt", {}, "debugger commands from the post fed on stdin"),
    ("15b-debugging-with-pdb", "post_mortem.py", "p 1 + 1\nq\n", {}, "debugger commands fed on stdin"),
    ("16-pyastgrep", "search_functions.py", None, {}, ""),
    ("17-metropolis", "metropolis_numpy.py", None, {}, ""),
    ("17-metropolis", "metropolis_pymc.py", None,
     {"num_samples = 10000": "num_samples = 300", "tune=1000": "tune=200", "chains=5": "chains=2"},
     "smoke run: 300 samples x 2 chains instead of 10,000 x 5 (the full run holds ~4 GB of draws)"),
    ("18-openmdao", "himmelblau_openmdao.py", None, {}, ""),
    ("19-software-as-a-religion", "language_graph.py", None, {}, ""),
    ("20-fractals", "mandelbrot.py", None, {}, ""),
    ("20-fractals", "mandelbrot_interactive.py", None, {}, ""),
    ("21-token-arms-race", "rope.py", None, {}, ""),
    ("21-token-arms-race", "sparse_attention.py", None, {}, ""),
    ("21-token-arms-race", "sparse_attention_fixed.py", None, {}, ""),
    ("21-token-arms-race", "moe.py", None, {}, ""),
    ("21-token-arms-race", "sliding_window_recurrence.py", None, {}, ""),
    ("23-maynard-cross-learning", "mcl.py", None, {}, ""),
    ("24-agent-generator", "agentgen.py", None, {}, ""),
    ("24-agent-generator", "-m pytest -q test_claims.py -p no:warnings", None, {}, "the claim tests"),
]
NOT_RUN = {
    "22-megaparse": "needs an OpenAI API key and your own PDF/PPTX files",
    "24-agent-generator/llm_generate.py": "needs an Anthropic API key (insert it at the top of the file)",
}


def run(folder, script, stdin, subs, timeout=900):
    cwd = ROOT / folder
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONHASHSEED="0", BOKEH_BROWSER="none")
    if script.startswith("-m"):
        cmd = [sys.executable] + script.split()
    else:
        path = cwd / script
        if subs:
            text = path.read_text()
            for a, b in subs.items():
                assert a in text, f"{script}: '{a}' not found"
                text = text.replace(a, b)
            tmp = Path(tempfile.mkdtemp()) / script
            tmp.write_text(text)
            path = tmp
        cmd = [sys.executable, str(path)]
    if stdin and (cwd / stdin).exists():
        stdin = (cwd / stdin).read_text()
    t = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, input=stdin or "", capture_output=True, text=True,
                           timeout=timeout, env=env)
        ok, out = p.returncode == 0, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired:
        ok, out = False, f"timeout after {timeout}s"
    return ok, time.time() - t, out


if __name__ == "__main__":
    pick = sys.argv[1:]
    rows = []
    for folder, script, stdin, subs, note in RUNS:
        if pick and not any(folder.startswith(p) for p in pick):
            continue
        ok, secs, out = run(folder, script, stdin, subs)
        tail = "\n".join(l for l in out.strip().splitlines()[-4:])
        print(f"{'PASS' if ok else 'FAIL'}  {folder}/{script}  {secs:5.1f}s")
        if not ok:
            print(out[-2000:])
        rows.append((folder, script, ok, secs, note, tail))
    if not pick:
        import importlib.metadata as md
        vers = {p: md.version(p) for p in ("numpy", "pandas", "matplotlib", "scikit-learn", "scipy",
                                           "torch", "pymc", "bokeh", "openmdao", "deap", "dabl",
                                           "networkx", "pyforest", "mitosheet", "pyastgrep", "sympy")}
        with open(ROOT / "RESULTS.md", "w") as f:
            f.write("# Run results\n\n")
            f.write(f"Python {platform.python_version()} on {platform.system()}. "
                    f"Generated by `python run_all.py`.\n\n")
            f.write("| Folder | Script | Result | Seconds | Note |\n|---|---|---|---|---|\n")
            for folder, script, ok, secs, note, _ in rows:
                f.write(f"| {folder} | `{script}` | {'pass' if ok else 'FAIL'} | {secs:.1f} | {note} |\n")
            for folder, why in NOT_RUN.items():
                f.write(f"| {folder} | (all) | not run | | {why} |\n")
            f.write("\nLibrary versions:\n\n")
            f.write(", ".join(f"{k} {v}" for k, v in vers.items()) + "\n")
