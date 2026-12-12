"""Select this checkout and its exact dependency units for compiler probes."""
import json
import subprocess
from pathlib import Path


def package_flags(root, build):
    root = Path(root).resolve()
    build = Path(build)
    if not build.is_absolute():
        build = root / build
    # Haddock uses a different dependency build plan. Re-enter the exec plan
    # before selecting units, rather than exposing both builds under one name.
    subprocess.run(["cabal", f"--builddir={build}", "exec", "--", "ghc", "--numeric-version"],
                   cwd=root, check=True, stdout=subprocess.DEVNULL)
    plan = json.loads((build / "cache/plan.json").read_text())
    libraries = [entry for entry in plan["install-plan"]
                 if entry.get("component-name") == "lib"
                 and entry["pkg-name"] == "slackblocks"
                 and entry.get("style") == "local"
                 and Path(entry["pkg-src"]["path"]).resolve() == root]
    if len(libraries) != 1:
        raise ValueError("Expected exactly one local Slackblocks library in the Cabal plan")
    library = libraries[0]
    units = [library["id"], *library["depends"]]
    names = {entry["id"]: entry["pkg-name"] for entry in plan["install-plan"]}
    return [*[arg for unit in units for arg in ("-hide-package", names[unit])],
            *[arg for unit in units for arg in ("-package-id", unit)]]
