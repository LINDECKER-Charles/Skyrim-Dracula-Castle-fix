"""Versions as `PatchVersion.Current` declares them."""

import re

# Semantic Versioning, without build metadata: the version also names the archive and the Nexus version.
RELEASE_VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?")


def release_version(text):
    if not isinstance(text, str) or not RELEASE_VERSION.fullmatch(text):
        raise ValueError(f"Expected a version shaped X.Y.Z, got {text!r}.")
    return text
