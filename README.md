# ovos-wordnet-plugin
<!-- agent-hint
covers: what the plugin does, how to install it, its persona configuration and one Python example
source: ovos_wordnet_plugin/__init__.py, pyproject.toml, tests/test_wordnet_plugin.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin answers questions about words from WordNet.
It gives definitions and word relations, such as synonyms, antonyms and hypernyms.
It has a retrieval engine for a persona and a toolbox for an agent.
The plugin maps 31 language codes to a WordNet lexicon.

## Install

```bash
uv pip install --prerelease=allow ovos-wordnet-plugin
```

Use the prerelease.
The package of the stable release 0.1.0 has no locale files, and that release registers the toolbox as `ovos-wordnet-tool`.

Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

The first lookup in a language downloads a lexicon, so it needs an internet connection.
Later lookups read the lexicon from the local database of the [`wn`](https://pypi.org/project/wn/) package.

## Configuration

The retrieval engine is a handler for [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona).
The stable release 0.7.1 of `ovos-persona` does not load retrieval engines, so install its prerelease:

```bash
uv pip install --prerelease=allow ovos-persona ovos-wordnet-plugin
```

Put the plugin in a persona file, for example `~/.config/ovos_persona/dictionary.json`:

```json
{
  "name": "Dictionary",
  "handlers": ["ovos-wordnet-plugin"],
  "ovos-wordnet-plugin": {
    "translate_plugin": "ovos-translate-plugin-server"
  }
}
```

The block with the plugin name holds these keys:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `lang` | The language of the session | Language of a `query()` call that gives no `lang` |
| `translate_plugin` | `language.translation_module` in `mycroft.conf`, else `ovos-translate-plugin-server` | Plugin that translates English definitions |

The package does not install a translation plugin.
Without one, a definition that the lexicon does not have comes in English.
[Languages](docs/languages.md) tells you how to set the translation up.

## Example

```python
from ovos_wordnet_plugin import Wordnet, WordnetRetrievalEngine

engine = WordnetRetrievalEngine()
passage, score = engine.query("what is the holonym of wheel", lang="en")[0]
print(score)                          # 0.9
print("wheeled vehicle" in passage)   # True

print(Wordnet.get_holonyms("belting", lang="en"))  # ['belt']
```

To ask about words by voice, use the prerelease of [ovos-skill-wordnet](https://github.com/OpenVoiceOS/ovos-skill-wordnet), which uses this engine.
The stable release 0.2.6 of the skill uses NLTK instead.
Some questions about a word relation get a definition or no answer from the skill ([skill issue #174](https://github.com/OpenVoiceOS/ovos-skill-wordnet/issues/174)).
For example, the skill answers `what is the antonym of {word}` with a definition of the word.

## Documentation

Start at the [documentation index](docs/index.md).

| Page | What you get there |
| :--- | :--- |
| [Questions and answers](docs/questions.md) | The sentences that the engine matches, and its answers |
| [Languages](docs/languages.md) | Lexicons, definitions, translation and limits for each language |
| [Agent tools](docs/tools.md) | `define_word`, `word_relations` and their bus messages |
| [Python use](docs/python.md) | The `Wordnet` class and the engine methods |
| [OVOS technical manual: agent plugins](https://openvoiceos.github.io/beta-technical-manual/agent-plugins-reference/) | Where this plugin is in the OVOS agent stack |

## Credits

The data comes from [WordNet](https://wordnet.princeton.edu/) projects:

- [Open English WordNet](https://github.com/globalwordnet/english-wordnet) 2024 for English.
- [ODENet](https://github.com/hdaSprachtechnologie/odenet) 1.4 for German.
- [Open Multilingual Wordnet](https://omwn.org/) 1.4 for the other languages.

Each lexicon has its own license.

## License

Apache-2.0, as `pyproject.toml` declares.
