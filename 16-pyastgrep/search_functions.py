# SnakeByte[16]: Enhancing Your Code Analysis with pyastgrep
import sys
from subprocess import run


def search_function_definitions(directory):
    # pyastgrep takes XPath over the AST: the post's bare 'FunctionDef' matches nothing,
    # './/FunctionDef' finds every function definition at any depth
    result = run(['pyastgrep', './/FunctionDef', directory], capture_output=True, text=True)
    print(result.stdout)


if __name__ == "__main__":
    # the post had a placeholder path; pass a directory, or default to this repo
    directory = sys.argv[1] if len(sys.argv) > 1 else ".."
    search_function_definitions(directory)
