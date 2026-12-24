"""Preview a project's Olympus tab layout without starting Herdr or changing tabs."""

import argparse
import json
from pathlib import Path
import tomllib


CONFIG = Path(".olympus/herdr.toml")
TAB_NAMES = {
    "aphrodite", "apollo", "ares", "artemis", "athena", "demeter",
    "dionysus", "hephaestus", "hera", "hermes", "hestia", "poseidon", "zeus",
}


def project_config(directory):
    """Use the target checkout, including linked worktrees, never the plugin's repo."""
    directory = directory.resolve()
    if not directory.is_dir():
        raise ValueError(f"Not a project directory: {directory}")
    for root in (directory, *directory.parents):
        if (root / ".git").exists():
            return root / CONFIG
    return directory / CONFIG


def read_scenarios(path):
    with path.open("rb") as stream:
        data = tomllib.load(stream)
    scenarios = data.get("scenarios")
    if set(data) != {"scenarios"} or not isinstance(scenarios, dict) or not scenarios:
        raise ValueError(f"{path}: expected [scenarios.<name>] tables")
    for name, entry in scenarios.items():
        if not name.strip() or name.startswith("-") or not isinstance(entry, dict):
            raise ValueError(f"Invalid scenario: {name!r}")
        if set(entry) - {"description", "tabs"} or not isinstance(entry.get("description", ""), str):
            raise ValueError(f"{name}: only a description string and tabs array are supported")
        tabs = entry.get("tabs")
        if not isinstance(tabs, list) or not tabs:
            raise ValueError(f"{name}: expected a nonempty tabs array")
        for tab in tabs:
            if not isinstance(tab, str) or tab not in TAB_NAMES:
                raise ValueError(f"{name}: unknown tab {tab!r}. Choose from {', '.join(sorted(TAB_NAMES))}")
        if len(set(tabs)) != len(tabs):
            raise ValueError(f"{name}: duplicate tab in configuration")
    return scenarios


def plan_tabs(scenarios, selected, existing):
    tabs = []
    for name in selected:
        if name not in scenarios:
            raise ValueError(f"Unknown scenario {name!r}. Available: {', '.join(scenarios)}")
        for tab in scenarios[name]["tabs"]:
            if tab not in tabs:
                tabs.append(tab)

    # Legacy spelling identifies an existing tab only. A plan never renames it.
    live = ["zeus" if label == "zhus" else label for label in existing]
    for tab in tabs:
        if live.count(tab) > 1:
            raise ValueError(f"Multiple live tabs match {tab!r}. Resolve their IDs first.")
    return {
        "tabs": tabs,
        "reuse": [tab for tab in tabs if tab in live],
        "missing": [tab for tab in tabs if tab not in live],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Target repository or subdirectory")
    parser.add_argument("--existing", action="append", default=[], metavar="LABEL",
                        help="An existing label in the target workspace. Repeat for each tab.")
    parser.add_argument("scenarios", nargs="*", help="Scenarios in priority order. Omit to list settings.")
    args = parser.parse_args()
    try:
        scenarios = read_scenarios(project_config(args.repo))
        result = (plan_tabs(scenarios, args.scenarios, args.existing)
                  if args.scenarios else {"scenarios": scenarios})
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
