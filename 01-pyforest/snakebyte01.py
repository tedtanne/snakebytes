# Snake_Byte[1]: PyForest
# The post's code is the install, which lives in install.sh.
# This file is a smoke check added for the repo: pyforest lazily imports
# the usual suspects (pd, np, plt, ...) the first time you touch them.
from pyforest import *  # noqa: F401,F403

df = pd.DataFrame({"x": np.arange(5)})  # noqa: F405  -- pd and np come from pyforest
print(df.describe())
print("lazily imported:", sorted(active_imports()))  # noqa: F405
