# SnakeBytes

<p align="center"><img src="assets/snakebytes-banner.svg?v=3" alt="SnakeBytes: code, ideas, experiments and blogs from Ted Tanner" width="100%"></p>

Every SnakeByte from [tedtanner.org](https://www.tedtanner.org), in order: small posts about Python, math and whatever i happened to be chewing on, each with code you can run. One folder per post. Each folder has the code as a runnable script, a README with a link back to the post and a list of anything changed to make it run in 2026, and `published.md` with every code block exactly as it appeared on the blog.

Stay curious. #iwishyouwater

| # | Post | Published | What it covers |
|---|---|---|---|
| 1 | [PyForest](01-pyforest/) | 2021-02-26 | Lazy imports for the usual data science suspects |
| 2 | [Comparisons and Equality](02-comparisons-and-equality/) | 2021-10-27 | `==` vs `is`, interning, chained comparisons |
| 3 | [Getting Strung Out](03-getting-strung-out/) | 2021-11-03 | Strings: quoting, escapes, slicing, immutability, methods |
| 4 | [Random and PseudoRandom Numbers](04-random-and-pseudorandom/) | 2021-11-10 | `random`, choice, randrange, a Gaussian histogram |
| 5 | [Range](05-range/) | 2021-11-17 | `range()`, loops, a parabola |
| 6 | [Algorithm Complexity](06-algorithm-complexity/) | 2021-12-08 | Big O by example, timed |
| 7 | [Pandas (Not The Animal)](07-pandas/) | 2022-08-17 | Series, DataFrames, `.loc` |
| 8 | [Intro to Mito](08-intro-to-mito/) | 2022-08-24 | A spreadsheet that writes pandas code |
| 9 | [XKCD Plots](09-xkcd-plots/) | 2022-08-31 | `plt.xkcd()` and the interoperability chart |
| 10 | [Module Packages](10-module-packages/) | 2022-09-14 | Packages, dotted and relative imports |
| 11 | [Linear Algebra, Matrices and Products](11-linear-algebra/) | 2022-10-19 | Vectors, matrices, dot and inner products |
| 12 | [Dabl](12-dabl/) | 2023-02-08 | Automated cleaning, plotting and baselines on Titanic |
| 13 | [The Describe Function](13-describe/) | 2023-03-15 | `df.describe()` on the breast cancer dataset |
| 14 | [Coding In Philosophical Frameworks](14-philosophical-frameworks/) | 2023-03-22 | A genetic algorithm for a Stoic, with DEAP |
| 15a | [Fourier, Discrete and Fast Transformers](15a-fourier-transforms/) | 2023-09-27 | The FFT of a 20 Hz sine |
| 15b | [Debugging With pdb In The Trenches](15b-debugging-with-pdb/) | 2024-05-22 | Breakpoints, stepping, post-mortem |
| 16 | [pyastgrep](16-pyastgrep/) | 2024-05-29 | Searching code by its syntax tree |
| 17 | [The Metropolis Algorithm](17-metropolis/) | 2024-10-03 | MCMC by hand and with PyMC |
| 18 | [Function Optimization with OpenMDAO](18-openmdao/) | 2025-01-15 | Minimizing Himmelblau's function |
| 19 | [Software As A Religion](19-software-as-a-religion/) | 2025-01-29 | A graph of which languages begat which |
| 20 | [Fractals Fractals Everywhere](20-fractals/) | 2025-04-23 | Mandelbrot, static and interactive, in Bokeh |
| 21 | [The Token Arms Race](21-token-arms-race/) | 2025-07-09 | RoPE, sliding-window attention, MoE, recurrence |
| 22 | [MegaParse](22-megaparse/) | 2025-10-15 | Parsing PDFs and slides for LLMs |
| 23 | [Maynard-Cross Learning](23-maynard-cross-learning/) | 2026-09-30 | A hive of bees as a single RL agent |
| 24 | [The Agent Generator](24-agent-generator/) | 2026 | Reverse engineering patent US 8,412,646, claim by claim |

Number 15 went out twice, so the two posts are 15a and 15b.

## Running them

```bash
pip install -r requirements.txt
python run_all.py          # runs everything, writes RESULTS.md
python run_all.py 21       # or just one
```

Plots are written to PNG or HTML files next to each script. [RESULTS.md](RESULTS.md) has the latest run, with library versions.

## What changed, and what didn't

The code is mine as published, with the smallest fixes needed to run on current Python and libraries. Every change is listed in that folder's README. A few worth calling out:

- **21** had a real bug: the sliding-window attention mask kept only the distant past, so the first rows of the output were NaN. The original is kept, with a NaN check added, next to a fixed version.
- **16**'s pyastgrep queries were not valid XPath. The working forms are in `queries.sh`.
- **12** needed a small shim because dabl, no longer maintained, calls a scikit-learn argument that was removed. With it, the result matches the post exactly.
- **2**, **3** and **11** had curly quotes and other blog-editor damage, now straight Python.
- **7** and **8** use the GeeksforGeeks `nba.csv`, which is not redistributed here; a two-row stand-in from the post's own output lets them run.
- **22** needs an OpenAI key and your own documents, so it is not run automatically.
- **24** runs offline as is. Its one LLM piece, `llm_generate.py`, calls Claude through the Anthropic SDK and needs an Anthropic API key: insert it at the top of that file. It is not run automatically.

## License

Apache 2.0 (see `LICENSE` and `NOTICE`), except `24-agent-generator/`, which is MIT. That folder reimplements US 8,412,646, a patent owned by its assignee; neither license grants rights under it.
