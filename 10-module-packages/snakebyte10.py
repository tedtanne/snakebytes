# Snake_Byte[10]: Module Packages
# dir1/dir2/mod.py and pkg/ were added so the post's import lines have
# something to import. Run from this folder.
import runpy

import dir1.dir2.mod
from dir1.dir2.mod import x

print(dir1.dir2.mod.x)
print(x)

# The relative imports from the post live in pkg/eggs.py; run it as a module:
runpy.run_module("pkg.eggs", run_name="__main__")
