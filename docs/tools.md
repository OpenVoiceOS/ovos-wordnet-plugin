# Agent tools
<!-- agent-hint
covers: the two tools of the toolbox, their arguments, results and bus messages
source: ovos_wordnet_plugin/__init__.py:WordnetToolbox, pyproject.toml, ovos-plugin-manager ovos_plugin_manager/templates/agent_tools.py
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

This page tells you how an agent or your code calls WordNet as a tool.
The toolbox is the class `WordnetToolbox`, with the entry point `ovos-wordnet-tools` in the group `opm.agents.toolbox`.
It reads no configuration keys.

## Example

```python
from ovos_wordnet_plugin import WordnetToolbox

toolbox = WordnetToolbox()
relations = toolbox.call_tool("word_relations", {"word": "wheel"})
print("wheeled vehicle" in relations.holonyms)  # True

definitions = toolbox.call_tool("define_word", {"word": "dog"})
for part_of_speech, definition in definitions.definitions:
    print(f"{part_of_speech}: {definition}")
```

## Arguments

| Tool | Argument | Type | Default |
| :--- | :--- | :--- | :--- |
| `define_word` | `word` | `str` | required |
| `define_word` | `lang` | `str` | `"en"` |
| `define_word` | `pos` | `str` | `"any"` |
| `word_relations` | `word` | `str` | required |
| `word_relations` | `lang` | `str` | `"en"` |
| `word_relations` | `pos` | `str` | `"noun"` |

`pos` takes `noun`, `verb`, `adjective` or `adverb`.
For `define_word`, another value searches all four.
For `word_relations`, another value means `noun`.

## Results

| Tool | Field | Type |
| :--- | :--- | :--- |
| `define_word` | `definitions` | `List[Tuple[str, str]]` |
| `define_word` | `examples` | `List[str]` |
| `word_relations` | `synonyms` | `List[str]` |
| `word_relations` | `antonyms` | `List[str]` |
| `word_relations` | `hypernyms` | `List[str]` |
| `word_relations` | `hyponyms` | `List[str]` |
| `word_relations` | `holonyms` | `List[str]` |

Each tool reads only the first sense of the word for a part of speech.

- `definitions` holds pairs of part of speech and definition, at most one for each part of speech.
- `examples` holds the examples of the senses that have a definition.
- `synonyms` holds all words of the sense, and the word that you asked about is one of them.
- `holonyms` holds member, part and substance holonyms.

`define_word` does not translate.
A lexicon with no definition for a sense gives no entry and no example for it.
[Languages](languages.md) lists the limits of each lexicon.

## Bus messages

A host that gives the toolbox a bus, as in `WordnetToolbox(bus=bus)`, connects these messages.
Each reply has the name of the request plus `.response`.

| Request | Data | Reply data |
| :--- | :--- | :--- |
| `ovos.persona.tools.discover` | none | `toolbox_id`, `tools` |
| `ovos.persona.tools.ovos-wordnet-tools.call` | `name`, `kwargs` | `toolbox_id` with `result` or `error` |
| `ovos.persona.tools.call` | `toolbox_id`, `name`, `kwargs` | `toolbox_id` with `result` or `error` |

The base class `ToolBox` of `ovos-plugin-manager` handles these messages.
The topic `ovos.persona.tools.call` needs `ovos-plugin-manager` 3.0.1a1 or later.

The manual lists the [toolboxes of OpenVoiceOS](https://openvoiceos.github.io/beta-technical-manual/tool-plugins/).

---
[← Languages](languages.md) · [Home](index.md) · [Next →](python.md)
