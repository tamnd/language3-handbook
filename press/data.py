"""Read the YAML files. The C reader of PyYAML is about ten times faster, and each file that many books use is read one time."""

import functools
import pathlib

import yaml

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def parse(text):
    return yaml.load(text, Loader=LOADER)  # noqa: S506, this is a safe loader


def load(path):
    """The data of a file. Do not change it: the next call gives the same object, if the file is the same."""
    path = pathlib.Path(path)
    s = path.stat()
    return _load(path, s.st_mtime_ns, s.st_size)


@functools.cache
def _load(path, time, size):
    return parse(path.read_text(encoding="utf-8"))
