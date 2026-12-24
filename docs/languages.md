# Languages
<!-- agent-hint
covers: which lexicon and patterns each language uses, where definitions come from and how translation works
source: ovos_wordnet_plugin/__init__.py:_WORDNET_IDS, ovos_wordnet_plugin/__init__.py:_LOCALE_FOLDER_MAP, ovos_wordnet_plugin/__init__.py:WordnetRetrievalEngine
generated: no
verify: python3 docs/check_examples.py
see: tools.md
-->

This page tells you what you get in your language and how to set up the translation of definitions.

## Support by language

The plugin reads only the part of a language tag before the first hyphen.
For example, `es-ES` and `es-CO` select the same data.

| Tag | Lexicon | Question patterns and answers |
| :--- | :--- | :--- |
| `pt-PT` | `omw-pt:1.4` | `pt-PT` |
| `pt-BR` | `omw-pt:1.4` | `pt-PT` |
| `es-CO` | `omw-es:1.4` | `es-ES` |
| `fr-FR` | `omw-fr:1.4` | `fr-FR` |
| `it-IT` | `omw-it:1.4` | `it-IT` |
| `de-DE` | `odenet:1.4` | `de-DE` |
| `nl-NL` | `omw-nl:1.4` | `en-US` |
| `da-DK` | `omw-da:1.4` | `da-DK` |
| `kab` | not supported | not supported |
| `hi-IN` | not supported | not supported |
| `bn-IN` | not supported | not supported |
| `mwr` | not supported | not supported |
| `ar` | `omw-ar:1.4` | `en-US` |
| `bg` | `omw-bg:1.4` | `en-US` |
| `ca` | `omw-ca:1.4` | `ca-ES` |
| `cmn` | `omw-cmn:1.4` | `en-US` |
| `el` | `omw-el:1.4` | `en-US` |
| `en` | `oewn:2024` | `en-US` |
| `eu` | `omw-eu:1.4` | `eu-ES` |
| `fi` | `omw-fi:1.4` | `en-US` |
| `gl` | `omw-gl:1.4` | `gl-ES` |
| `he` | `omw-he:1.4` | `en-US` |
| `hr` | `omw-hr:1.4` | `en-US` |
| `id` | `omw-id:1.4` | `en-US` |
| `is` | `omw-is:1.4` | `en-US` |
| `ja` | `omw-ja:1.4` | `en-US` |
| `lt` | `omw-lt:1.4` | `en-US` |
| `nb` | `omw-nb:1.4` | `en-US` |
| `nn` | `omw-nn:1.4` | `en-US` |
| `pl` | `omw-pl:1.4` | `en-US` |
| `ro` | `omw-ro:1.4` | `en-US` |
| `sk` | `omw-sk:1.4` | `en-US` |
| `sl` | `omw-sl:1.4` | `en-US` |
| `sv` | `omw-sv:1.4` | `en-US` |
| `th` | `omw-th:1.4` | `en-US` |
| `zsm` | `omw-zsm:1.4` | `en-US` |

A language with no lexicon gives an empty result.
Mandarin Chinese needs the code `cmn`, so `zh-CN` finds nothing.
Standard Malay needs the code `zsm`, so `ms-MY` finds nothing.

## Where definitions come from

The retrieval engine uses the definition of the lexicon when the sense has one.
English definitions come from Open English WordNet.
Many OMW lexicons have no definitions, and a German sense can also have none.

For a sense with no definition, the engine does these steps:

1. It looks up the same spelling in Open English WordNet, with the same part of speech.
2. If English does not have that spelling, it follows the interlingual index of the sense to the English sense.
3. It translates the English definition into your language.

Step 1 comes first, so a word that English also has can get the definition of the English word.

The toolbox and the `Wordnet` class do not do these steps.
They return only the definitions of the lexicon.

## Set up translation

The engine loads one translation plugin when it starts.
It takes the plugin name from the `translate_plugin` key, then from `mycroft.conf`:

```json
{
  "language": {
    "translation_module": "ovos-translate-plugin-server"
  }
}
```

The plugin `ovos-translate-plugin-server` comes from a separate package:

```bash
uv pip install --prerelease=allow ovos-translate-server-plugin
```

Use the prerelease, because the stable release 0.0.5 does not accept `ovos-plugin-manager` 3.

The engine gives the translation plugin the block `language.<plugin name>` of `mycroft.conf`.
With no `host` key, [the server plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin) sends each definition to a public server.

When no translation plugin loads, or when the translation fails, you get the English definition.

## Limits

| Language | Limit |
| :--- | :--- |
| Arabic | The `wn` package has no lexicon `omw-ar`, so each lookup finds nothing ([issue #23](https://github.com/OpenVoiceOS/ovos-wordnet-plugin/issues/23)). |
| OMW lexicons | Hypernym, hyponym and holonym questions get no answer unless the `wn` database holds `omw-en:1.4`. Antonym questions get no answer, also with `omw-en:1.4` ([issue #25](https://github.com/OpenVoiceOS/ovos-wordnet-plugin/issues/25)). |
| German | Antonym questions usually get no answer ([issue #26](https://github.com/OpenVoiceOS/ovos-wordnet-plugin/issues/26)). |

A lookup holds one lock for all of WordNet.
The translation call and a lexicon download run inside a lookup, so other lookups wait for them.

---
[← Questions and answers](questions.md) · [Home](index.md) · [Next →](tools.md)
