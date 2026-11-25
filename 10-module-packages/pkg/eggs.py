# relative imports only work inside a package
from . import spam        # relative to this package
from .spam import name

print("eggs sees", spam.name, name)
