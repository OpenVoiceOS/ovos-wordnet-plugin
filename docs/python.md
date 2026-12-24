# Python use
<!-- agent-hint
covers: the public methods of Wordnet and of the retrieval engine
source: ovos_wordnet_plugin/__init__.py:Wordnet, ovos_wordnet_plugin/__init__.py:WordnetRetrievalEngine
generated: no
verify: python3 docs/check_examples.py
see: questions.md
-->

This page tells you how to read WordNet from your own code.

## Example

```python
from ovos_wordnet_plugin import NOUN, Wordnet, WordnetRetrievalEngine

print(Wordnet.get_holonyms("belting", lang="en"))  # ['belt']

for sense in Wordnet.search("bank", pos=NOUN, lang="en"):
    print(sense["definition"])

engine = WordnetRetrievalEngine()
for passage, score in engine.query("bank", lang="en", k=3):
    print(score, passage)
```

## The Wordnet class

The parts of speech are the constants `NOUN`, `VERB`, `ADJ` and `ADV`.
Pass `lang` by name, because `synset` comes before it.
A method that takes `synset` uses the first sense of the word when you give none.

| Method | Returns |
| :--- | :--- |
| `get_synsets(word, pos=NOUN, lang='en')` | The `wn` synsets of the word |
| `get_definition(word, pos=NOUN, synset=None, lang='en')` | The definition in the lexicon, or `None` |
| `get_examples(word, pos=NOUN, synset=None, lang='en')` | Usage examples |
| `get_lemmas(word, pos=NOUN, synset=None, lang='en')` | All words of the sense |
| `get_hypernyms(word, pos=NOUN, synset=None, lang='en')` | Words of the direct `hypernym` senses |
| `get_hyponyms(word, pos=NOUN, synset=None, lang='en')` | Words of the direct `hyponym` senses |
| `get_holonyms(word, pos=NOUN, synset=None, lang='en')` | Member, part and substance holonyms |
| `get_root_hypernyms(word, pos=NOUN, synset=None, lang='en')` | Words at the top of the hypernym chain |
| `get_antonyms(word, pos=NOUN, synset=None, lang='en')` | Antonyms of the word in that sense |
| `common_hypernyms(word, word2, pos=NOUN, lang='en')` | Words of the lowest hypernyms that the first senses of both words share |
| `get(word, pos=NOUN, lang='en')` | A `dict` with the data of the first sense |
| `search(word, pos=NOUN, lang='en')` | One such `dict` for each sense |

The `dict` has the keys `definition`, `lemmas`, `antonyms`, `holonyms`, `hyponyms`, `hypernyms`, `root_hypernyms` and `examples`.
`get` returns `{}` when it finds no sense.
A method with a list result returns an empty list for an unknown word or language.

## The engine

`WordnetRetrievalEngine(config=None, translator=None)` takes the keys of the [persona configuration](../README.md#configuration).
A `translator` object that you pass replaces the translation plugin.

- `query(query, lang=None, k=15)` returns a list of `(passage, score)` pairs. [Questions and answers](questions.md) describes them.
- `get_definition(word, lang="en")` returns the first definition of the word, or `None`. It tries noun, verb, adjective, then adverb, and it translates as [Languages](languages.md) says.

## Threads and the wn package

You can call the methods from several threads, and one lock puts the lookups in sequence.
An import of `ovos_wordnet_plugin` sets `wn.config.allow_multithreading` and closes the open `wn` database connections.

---
[← Agent tools](tools.md) · [Home](index.md)
