import os
import sys


if any("pytest" in argument.lower() for argument in sys.argv):
    os.environ.setdefault("PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1")
