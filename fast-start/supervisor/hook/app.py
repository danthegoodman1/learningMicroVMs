"""py_child.py behind the imports of a mid-sized app."""
import app_imports  # noqa: F401

with open("/py_child.py") as f:
    exec(compile(f.read(), "/py_child.py", "exec"))
