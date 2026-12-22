"""Prime file for clone_probe.py: uses each source of randomness, and reads a
variable, before the snapshot, as a real app's warm-up might."""
import os
import random
import ssl
import tempfile

random.random()
ssl.RAND_bytes(16)
tempfile.mktemp()
os.environ.get("PROBE_CONFIG")
