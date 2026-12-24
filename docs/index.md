# ovos-wordnet-plugin documentation
<!-- agent-hint
covers: the reading order of the pages and a first lookup
source: ovos_wordnet_plugin/__init__.py, tests/test_wordnet_plugin.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Ask WordNet what a word means and how it relates to other words, from OpenVoiceOS or from Python.

The plugin maps 31 language codes to a WordNet lexicon.

## Quickstart

```bash
uv pip install --prerelease=allow ovos-wordnet-plugin
```

```python
from ovos_wordnet_plugin import Wordnet

print(Wordnet.get_holonyms("belting", lang="en"))  # ['belt']
```

The [README](../README.md) gives the persona configuration.

## Pages

| Page | What you get there |
| :--- | :--- |
| [Questions and answers](questions.md) | The sentences that the engine matches, its answers, and the sentences that fail |
| [Languages](languages.md) | The lexicon of each language, where definitions come from, and translation |
| [Agent tools](tools.md) | The arguments, results and bus messages of the two tools |
| [Python use](python.md) | The `Wordnet` methods and the engine methods |
