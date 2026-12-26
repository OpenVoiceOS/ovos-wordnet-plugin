# Questions and answers
<!-- agent-hint
covers: which sentences the retrieval engine matches and what it answers
source: ovos_wordnet_plugin/__init__.py:LocaleIntentParser, ovos_wordnet_plugin/__init__.py:WordnetRetrievalEngine.query, ovos_wordnet_plugin/locale/
generated: no
verify: python3 docs/check_examples.py
see: languages.md
-->

This page tells you what you can send to the retrieval engine and what comes back.
The engine takes a question or a bare word.

## Example

The sentence `what is the holonym of wheel` asks for the relation `holonym` of the word `wheel`.
The answer names `wheeled vehicle`, and its score is 0.9.

```python
from ovos_wordnet_plugin import LocaleIntentParser

parser = LocaleIntentParser("en")
print(parser.parse("what is the definition of dog"))  # ('definition', 'dog')
print(parser.parse("tell me a joke"))                 # None
```

## How the engine reads a sentence

1. It removes spaces at both ends and the characters `?!.,;` at the end.
2. It changes the sentence to lower case.
3. It compares the sentence with the patterns of the language, in the order of the table below.
4. It takes the text at `{word}` as the word.

## Questions in English

In a pattern, `{word}` is the word that you ask about.

| Relation | You say | The answer is one of |
| :--- | :--- | :--- |
| `definition` | `what is a {word}`<br>`what is the definition of {word}` | `{word} means {definition}`<br>`The definition of {word} is {definition}`<br>`{word}: {definition}` |
| `antonym` | `what are the antonyms of {word}`<br>`what is a antonym of {word}`<br>`what is the antonym of {word}` | `The antonym of {word} is {output_word}`<br>`The opposite of {word} is {output_word}`<br>`{word} is the opposite of {output_word}` |
| `hypernym` | `what are the hypernyms of {word}`<br>`what is a hypernym of {word}`<br>`what is the hypernym of {word}` | `{word} is a type of {output_word}`<br>`{word} is a kind of {output_word}`<br>`A hypernym of {word} is {output_word}` |
| `hyponym` | `what are the hyponyms of {word}`<br>`what is a hyponym of {word}`<br>`what is the hyponym of {word}` | `A type of {word} is {output_word}`<br>`{output_word} is a kind of {word}`<br>`A hyponym of {word} is {output_word}` |
| `holonym` | `what are the holonyms of {word}`<br>`what is a holonym of {word}`<br>`what is the holonym of {word}` | `{output_word} is the whole that {word} belongs to`<br>`A holonym of {word} is {output_word}` |
| `lemma` | `what are the lemmas of {word}`<br>`what is a lemma of {word}`<br>`what is the lemma of {word}` | `Synonyms for {word} include {output_word}`<br>`{word} can also be called {output_word}`<br>`Other words for {word} are {output_word}` |

The engine compares the relations in this order: antonym, hypernym, hyponym, holonym, lemma, definition.
The `lemma` question gives the synonyms of the word.

## The answer to a question

The engine looks at the word as a noun, a verb, an adjective and then an adverb.
For each one, it reads only the first sense.
The first one that has data for the relation gives the answer.

- The answer holds at most five words in `{output_word}`.
- The `lemma` answer leaves out the word that you asked about.
- The engine picks one answer sentence at random.
- The score is 0.9.

A question with no data gives an empty list.
The engine does not speak a sentence to say that it found nothing.

## A bare word

A sentence that matches no pattern is one word to look up, as a whole.
The engine looks it up as you sent it, without steps 1 and 2.
The engine returns one passage for each sense that has a definition:

```text
<word> (<part of speech>): <definition>. Also known as: <synonyms>. Example: <example>
```

- `Also known as` holds at most four synonyms. The passage omits it when there is none.
- `Example` holds the first example of the sense. The passage omits it when there is none.
- The part of speech and the two labels are in English in every language.
- `query()` returns at most `k` passages, and `k` is 15 by default.

| Passage | Score |
| :--- | :--- |
| Answer to a question | 0.9 |
| Noun or verb sense | 0.7 |
| Adjective or adverb sense | 0.65 |

## Questions in other languages

The engine has patterns and answers for `en-US` and for the locales below.
Another language uses the `en-US` ones.
Each cell shows one pattern from the locale file, where `(a|b)` means `a` or `b`.

| Locale | A definition question | An antonym question |
| :--- | :--- | :--- |
| `pt-PT` | `(define\|qual é a definição de) {word}` | `qual é o antônimo de {word}` |
| `fr-FR` | `Quelle est la définition de {word}` | `Quel est l'antonyme de {word}` |
| `it-IT` | `qual è la definizione di {word}` | `quali sono gli antoni di {word}` |
| `de-DE` | `was ist die Definition von {word}` | `was ist das Gegenteil von {word}` |
| `da-DK` | `hvad er en {word}` | `hvad er antonymet til {word}` |
| `ca-ES` | `què és {word}` | `(digues\|digue'm\|digues-me\|dona\|dóna\|dona'm\|dóna'm\|indica\|indica'm\|quins són\|vull saber) els antònims de {word}` |
| `es-ES` | `¿Qué es {word}?` | `¿Cuál es el antónimo de {word}?` |
| `eu-ES` | `zer da {word}` | `zein da honen antonimoa {word}` |
| `gl-ES` | `que é {word}` | `cal é o antónimo de {word}` |

The files under [`ovos_wordnet_plugin/locale/`](../ovos_wordnet_plugin/locale/) hold all the patterns and answers.
[Limits](languages.md#limits) lists the relations that get no answer in some languages.

## Sentences that fail

These limits come from the locale files. [Issue #27](https://github.com/OpenVoiceOS/ovos-wordnet-plugin/issues/27) tracks each row that names no other issue.
A sentence that matches no pattern is a bare word, so the engine usually finds nothing.

| Locale | Limit |
| :--- | :--- |
| `en-US` | No pattern has the word `synonym`, and none has `an antonym`. Ask for the `lemma` or for `the antonym` ([skill issue #174](https://github.com/OpenVoiceOS/ovos-skill-wordnet/issues/174)). |
| `en-US` | No pattern starts with `what is an`, so `what is an apple` does not match. Ask for `the definition of apple`. |
| `pt-PT` | The antonym, holonym, hypernym and hyponym patterns use `antônimo`, `holônimo`, `hiperônimo` and `hipônimo`. The European spellings with `ó` do not match. |
| `pt-PT` | `o que é {word}` needs `um` or `uma` before the word. |
| `it-IT` | The `.intent` files are machine translations. No antonym pattern has `antonimo`, no holonym pattern has `olonimo`, and no hypernym pattern has `iperonimo`. |
| `de-DE` | `was sind Unterkategorien von {word}` needs `die` before `Unterkategorien`. |
| `da-DK` | The pattern `hvad er definitionen af` has two zero-width spaces before `{word}`, so typed text does not match it. Use `hvad er en {word}`. |
| `ca-ES` | The hypernym patterns also take `sinònim`, so the engine reads a synonym question as a hypernym question. |
| `ca-ES` | The definition and lemma patterns need a space after `d'`. |
| `es-ES` | Each pattern starts with `¿`, so a sentence without it does not match ([issue #24](https://github.com/OpenVoiceOS/ovos-wordnet-plugin/issues/24)). |
| `eu-ES` | Two hypernym patterns ask for a `holonimo`, so the engine reads those holonym questions as hypernym questions. |

---
[Home](index.md) · [Next →](languages.md)
