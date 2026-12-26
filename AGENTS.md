# AGENTS.md

`ovos-wordnet-plugin` exposes WordNet to OpenVoiceOS as a retrieval engine and as an agent toolbox.
The `wn` package holds the data.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_wordnet_plugin/__init__.py` | All the code: `Wordnet`, `LocaleIntentParser`, `WordnetRetrievalEngine`, `WordnetToolbox` |
| `ovos_wordnet_plugin/locale/<lang>/` | `.intent` question patterns and `.dialog` answers |
| `ovos_wordnet_plugin/version.py` | Version, written by the release workflows |
| `tests/` | Lookups, locale files in the wheel, threads |
| `docs/` | User pages and `check_examples.py` |
| `pyproject.toml` | Dependencies and the two entry points |

Entry points:

- `opm.agents.retrieval`: `ovos-wordnet-plugin`
- `opm.agents.toolbox`: `ovos-wordnet-tools`

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest setuptools wheel
.venv/bin/python -m pytest tests/
uvx ruff check
python3 docs/check_examples.py
```

The tests download lexicons on first use, so they need an internet connection.

## CI

| Workflow | What it does |
| :--- | :--- |
| `build-tests.yml` | Builds and installs the package, then runs `pytest` on `tests` |
| `coverage.yml` | Runs `tests/` with coverage of `ovos_wordnet_plugin` |
| `lint.yml` | Runs `ruff check` |
| `opm-check.yml` | Finds and imports the entry point `ovos-wordnet-plugin` and checks its interface |
| `license_check.yml`, `pip_audit.yml` | Check dependency licenses and known vulnerabilities |
| `repo-health.yml`, `release-preview.yml` | Check the repository and preview the release |
| `release_workflow.yml`, `publish_stable.yml` | Publish the alpha and the stable release |
| `conventional-label.yml` | Adds a label to a pull request from its conventional title |

All workflows except `conventional-label.yml` call `OpenVoiceOS/gh-automations`.

## Rules that the tests enforce

- The wheel holds every file under `ovos_wordnet_plugin/locale/`.
- A question with no result, such as `what is a good restaurant near me`, returns an empty list.
- `WordnetToolbox` accepts `config` and `bus`, and it answers the bus messages.
- `query()` and `get_definition()` of the engine take the shared lock, and a partly read `Wordnet.search()` does not hold it.
- The plugin works from threads when other code opened `wn` before the import.
- `get_holonyms()` returns each holonym once, without the words of the sense itself.

## Docs

Run `python3 docs/check_examples.py` after a change to a locale file, a default, a signature or a language map.
