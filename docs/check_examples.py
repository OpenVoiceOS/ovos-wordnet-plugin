"""Compare the tables and examples of the pages with the source files.

Reads the package as text and as an AST. Imports only the standard library.
Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_wordnet_plugin"
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK",
           "kab", "hi-IN", "bn-IN", "mwr"]

source = (PACKAGE / "__init__.py").read_text(encoding="utf-8")
tree = ast.parse(source)
failures = []


def check(what, documented, actual):
    print(f"checked: {what}")
    if documented != actual:
        failures.append(f"{what}\n  pages : {documented!r}\n  source: {actual!r}")


def page(name):
    path = ROOT / name if name == "README.md" else ROOT / "docs" / name
    return path.read_text(encoding="utf-8")


def rows(name, first_header, second_header=None):
    """Return the body rows of the table that starts with the given headers."""
    lines = page(name).splitlines()
    for i, line in enumerate(lines):
        cells = split(line)
        if cells[:1] == [first_header] and (second_header is None or cells[1] == second_header):
            body = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                body.append(split(row))
            return body
    failures.append(f"{name}: no table with the header {first_header!r}")
    return []


def split(line):
    if not line.startswith("|"):
        return []
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)[1:-1]]


def ticked(cell):
    return re.findall(r"`([^`]*)`", cell)


def assigned(name):
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            if getattr(target, "id", None) == name:
                return node.value
    raise KeyError(name)


def classdef(name):
    return next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name)


def locale(folder, filename):
    text = (PACKAGE / "locale" / folder / filename).read_text(encoding="utf-8")
    return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]


lexicons = ast.literal_eval(assigned("_WORDNET_IDS"))
folders = ast.literal_eval(assigned("_LOCALE_FOLDER_MAP"))
relations = ast.literal_eval(assigned("_INTENT_TYPES"))

# languages.md: support table
table = rows("languages.md", "Tag")
tags = [ticked(r[0])[0] for r in table]
check("leader tags come first", tags[:len(LEADERS)], LEADERS)
check("every lexicon code has a row",
      sorted({t.split("-")[0] for t in tags} & set(lexicons)), sorted(lexicons))
for tag, row in zip(tags, table):
    short = tag.split("-")[0]
    if short in lexicons:
        check(f"row {tag}", [ticked(row[1]), ticked(row[2])],
              [[lexicons[short]], [folders.get(short, "en-US")]])
    else:
        check(f"row {tag}", row[1:], ["not supported", "not supported"])
for name in ("README.md", "index.md"):
    check(f"{name}: number of language codes",
          re.findall(r"maps (\d+) language codes", page(name)), [str(len(lexicons))])

# questions.md: English patterns and answers
table = rows("questions.md", "Relation")
check("relations listed", sorted(ticked(r[0])[0] for r in table), sorted(relations))
for row in table:
    relation = ticked(row[0])[0]
    check(f"en-US {relation} patterns", sorted(ticked(row[1])), sorted(locale("en-US", f"{relation}.intent")))
    check(f"en-US {relation} answers", sorted(ticked(row[2])), sorted(locale("en-US", f"{relation}.dialog")))
order = re.search(r"in this order: ([a-z, ]+)\.", page("questions.md"))
check("match order", order.group(1).split(", ") if order else None, list(relations))

# questions.md: one pattern for each other locale
table = rows("questions.md", "Locale", "A definition question")
check("locales with patterns", sorted(ticked(r[0])[0] for r in table),
      sorted(set(folders.values()) - {"en-US"}))
for row in table:
    folder = ticked(row[0])[0]
    for cell, filename in ((row[1], "definition.intent"), (row[2], "antonym.intent")):
        sentence = ticked(cell)[0]
        check(f"{folder} {filename}: {sentence}", sentence in locale(folder, filename), True)

# questions.md: each listed limit is in the locale files


def everything(folder, kind):
    return " ".join(locale(folder, f"{kind}.intent"))


check("en-US has no 'synonym' and no 'an antonym' pattern",
      any("synonym" in everything("en-US", r) or "an antonym" in everything("en-US", r) for r in relations), False)
check("en-US has no 'what is an' pattern",
      any("what is an " in everything("en-US", r) for r in relations), False)
check("ca-ES definition and lemma need a space after d'",
      ["d') {word}" in everything("ca-ES", "definition"), "|d'|per a|per) {word}" in everything("ca-ES", "lemma")],
      [True, True])
check("pt-PT uses only the circumflex spellings",
      any(word in everything("pt-PT", r) for r in relations
          for word in ("antónimo", "holónimo", "hiperónimo", "hipónimo")), False)
check("pt-PT definition has an empty article choice", "(uma|um|)" in everything("pt-PT", "definition"), True)
check("it-IT has no 'antonimo', no 'olonimo' and no 'iperonimo'",
      ["antonimo" in everything("it-IT", "antonym"), "olonimo" in everything("it-IT", "holonym"),
       "iperonimo" in everything("it-IT", "hypernym")], [False, False, False])
check("de-DE hyponym has an empty article choice", "(die|)" in everything("de-DE", "hyponym"), True)
check("da-DK definition has zero-width spaces", "af \u200b\u200b{word}" in everything("da-DK", "definition"), True)
check("ca-ES hypernym takes 'sinònim'", "sinònim" in everything("ca-ES", "hypernym"), True)
check("es-ES patterns start with the inverted mark",
      all(ln.startswith("¿") for r in relations for ln in locale("es-ES", f"{r}.intent")), True)
check("eu-ES hypernym lines that ask for a holonym",
      sum("holonimo" in ln for ln in locale("eu-ES", "hypernym.intent")), 2)

# questions.md: scores and k
scores = assigned("_POS_SCORE")
names = {"NOUN": "noun", "VERB": "verb", "ADJ": "adjective", "ADV": "adverb"}
by_pos = {names[k.id]: v.value for k, v in zip(scores.keys, scores.values)}
documented = {r[0]: float(r[1]) for r in rows("questions.md", "Passage")}
check("passage scores", documented, {
    "Answer to a question": float(re.search(r"return \[\(passage, ([\d.]+)\)\]", source).group(1)),
    "Noun or verb sense": by_pos["noun"] if by_pos["noun"] == by_pos["verb"] else None,
    "Adjective or adverb sense": by_pos["adjective"] if by_pos["adjective"] == by_pos["adverb"] else None,
})
engine = classdef("WordnetRetrievalEngine")
query = next(n for n in engine.body if getattr(n, "name", None) == "query")
check("default k", re.findall(r"`k` is (\d+) by default", page("questions.md")),
      [str(query.args.defaults[-1].value)])

# README: configuration keys and persona file
keys = {n.args[0].value for n in ast.walk(tree)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "self.config.get"}
table = rows("README.md", "Key")
# `lang` is read by the base class AbstractAgentEngine of ovos-plugin-manager
check("engine configuration keys", sorted(ticked(r[0])[0] for r in table), sorted(keys | {"lang"}))
row = next(r for r in table if ticked(r[0]) == ["translate_plugin"])
check("default translation plugin", ticked(row[1])[-1],
      re.search(r'"translation_module", "([^"]+)"', source).group(1))
entry_points = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["entry-points"]
persona = json.loads(re.search(r"```json\n(.*?)```", page("README.md"), re.S).group(1))
check("persona handler is the retrieval entry point", persona["handlers"],
      list(entry_points["opm.agents.retrieval"]))
check("tools.md names the toolbox entry point",
      all(f"`{n}`" in page("tools.md") for n in entry_points["opm.agents.toolbox"]), True)

# tools.md: arguments and results
TOOLS = {"define_word": ("DefineWordArgs", "DefineWordOutput"),
         "word_relations": ("WordRelationsArgs", "WordRelationsOutput")}


def fields(name):
    return [n for n in classdef(name).body if isinstance(n, ast.AnnAssign)]


expected_args, expected_results = [], []
for tool, (args, output) in TOOLS.items():
    for field in fields(args):
        default = field.value.args[0].value
        shown = "required" if default is Ellipsis else json.dumps(default)
        expected_args.append([tool, field.target.id, ast.unparse(field.annotation), shown])
    for field in fields(output):
        expected_results.append([tool, field.target.id, ast.unparse(field.annotation)])
check("tool arguments", [[c.strip("`") for c in r] for r in rows("tools.md", "Tool", "Argument")],
      expected_args)
check("tool results", [[c.strip("`") for c in r] for r in rows("tools.md", "Tool", "Field")],
      expected_results)

# python.md: Wordnet methods
signatures = []
for node in classdef("Wordnet").body:
    if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
        args = [a.arg for a in node.args.args if a.arg != "cls"]
        first = len(args) - len(node.args.defaults)
        for i, default in enumerate(node.args.defaults):
            args[first + i] += f"={ast.unparse(default)}"
        signatures.append(f"{node.name}({', '.join(args)})")
check("Wordnet methods", sorted(ticked(r[0])[0] for r in rows("python.md", "Method")),
      sorted(signatures))

# every page: Python blocks parse, imports exist, shown values are test assertions
defined = {n.name for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef))}
defined |= {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets
            if isinstance(t, ast.Name)}
tests = (ROOT / "tests" / "test_wordnet_plugin.py").read_text(encoding="utf-8")
BACKED = {
    "print(Wordnet.get_holonyms(\"belting\", lang=\"en\"))  # ['belt']":
        'assertEqual(Wordnet.get_holonyms("belting", lang="en"), ["belt"])',
    'print("wheeled vehicle" in passage)   # True':
        'assertIn("wheeled vehicle", results[0][0])',
    'print("wheeled vehicle" in relations.holonyms)  # True':
        'assertIn("wheeled vehicle", Wordnet.get_holonyms("wheel", lang="en"))',
    'print(score)                          # 0.9':
        "assertAlmostEqual(score, 0.9)",
    "print(parser.parse(\"what is the definition of dog\"))  # ('definition', 'dog')":
        'self.assertEqual(intent_type, "definition")',
    'print(parser.parse("tell me a joke"))                 # None':
        'self.parser.parse("tell me a joke")',
}
for name in ["README.md", "index.md", "questions.md", "languages.md", "tools.md", "python.md"]:
    for block in re.findall(r"```python\n(.*?)```", page(name), re.S):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_wordnet_plugin":
                check(f"{name}: imported names exist",
                      [a.name for a in node.names if a.name not in defined], [])
        for line in block.splitlines():
            if "  # " in line:
                check(f"{name}: output of {line.split('  #')[0]}",
                      line in BACKED and BACKED[line] in tests, True)

if failures:
    print("\nDIFFERENCES:")
    print("\n".join(failures))
    sys.exit(1)
print("pages and source agree")
