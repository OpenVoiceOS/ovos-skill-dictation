# ovos-skill-dictation

An OpenVoiceOS conversational skill that writes spoken sentences to a text file.

## Map

| Path | Content |
| --- | --- |
| `__init__.py` | the whole skill, class `DictationSkill` |
| `locale/<lang>/intents/` | `start_dictation.intent`, `stop_dictation.intent`, `stop_keyword.voc`, `name.entity` |
| `locale/<lang>/dialogs/` | spoken answers |
| `locale/<lang>/skill.json` | skill metadata |
| `test/unittests/` | loading, dictation state, file name, GUI session tests |
| `test/end2end/` | intent routing tests and golden utterances |
| `pyproject.toml` | package, dependencies, entry point `ovos-skill-dictation.openvoiceos` |
| `version.py` | version, written by the release workflow |
| `docs/` | user documentation |

The root folder is the package `ovos_skill_dictation`.

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow ".[test]"
.venv/bin/pytest test/unittests        # build-tests.yml, coverage.yml
.venv/bin/pytest test/end2end/         # ovoscope.yml
ruff check . --exclude _gh_automations # lint.yml
python3 docs/check_examples.py         # compares the docs with the source
```

## Rules that tests and workflows enforce

- Each locale with an `.intent` file has a `test/end2end/golden_utterances_<lang>.jsonl` file.
- A `negative_utterances_<lang>.jsonl` file exists for `en-US`, and only for locales that have golden rows.
- Golden rows route to their intent. The minimum routing rate is in `pyproject.toml`, `ovoscope_min_routing_rate`.
- `locale/en-US/` must exist (`skill-check.yml`).
- `ovos-workshop` registers `name.entity`. The skill makes no registration call. A test reads the values "shopping list" and "meeting notes".
- Each GUI message carries the session of the caller.
- The stop intent speaks the `stop` dialog during a dictation and the `not_dictating` dialog at other times.

## Documentation

When you change an intent, an end word, a dialog, a configuration key or a bus message, run `python3 docs/check_examples.py`.
