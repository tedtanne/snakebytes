# Code exactly as published

SnakeByte[16]: Enhancing Your Code Analysis with pyastgrep (2024-05-29)
https://www.tedtanner.org/snakebyte16-enhancing-your-code-analysis-with-pyastgrep/

Every code block from the post, in order, unedited. The runnable version lives next to this file.

## Block 1

```
(base)tcjr% pip install pyastgrep #dont actually type the tctjr part that is my virtualenv
```

## Block 2

```
pyastgrep 'FunctionDef'
```

## Block 3

```
pyastgrep 'arg(arg=config)'
```

## Block 4

```
pyastgrep 'Call(func=Name(id=MyClass))'
```

## Block 5

```
pyastgrep 'Call(func=Name(id=print))'
```

## Block 6

```
import os  
from subprocess import run  
  
def search_function_definitions(directory):  
    result = run(['pyastgrep', 'FunctionDef', directory], capture_output=True, text=True)  
    print(result.stdout)  
  
if __name__ == "__main__":  
    directory = "path/to/your/codebase" #yes this is not optimal folks just an example.  
    search_function_definitions(directory)
```

