#!/usr/bin/env bash
# SnakeByte[16]: the pyastgrep queries from the post, run against this repo.
# pip install pyastgrep
#
# pyastgrep queries are XPath over Python's AST. The forms in the post
# ('FunctionDef', 'arg(arg=config)', 'Call(func=Name(id=print))') are not valid
# XPath: the first silently matches nothing, the others are rejected. The
# working equivalents:
cd "$(dirname "$0")/.."
pyastgrep './/FunctionDef' . | head -20                  # every function definition
pyastgrep './/arg[@arg="config"]' .                      # every parameter named config
pyastgrep './/Call/func/Name[@id="Problem"]' .           # every call to Problem(...) (MyClass in the post)
pyastgrep './/Call/func/Name[@id="print"]' . | head -20  # every print(...)
