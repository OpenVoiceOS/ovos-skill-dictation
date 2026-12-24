#!/usr/bin/env python3
"""Compare the tables and examples of README.md and docs/ with the source files.

Reads the sources as text or as an AST. Imports only the standard library.
"""
import ast
import json
import re
import sys
import tomllib
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
errors = []
compared = 0


def check(ok, what):
    global compared
    compared += 1
    if not ok:
        errors.append(what)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def lines(path):
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def expand(template):
    """All sentences of a template with [optional] and (a|b) parts."""
    def parse(i, stop):
        options, current = [], [""]
        while i < len(template) and template[i] not in stop:
            char = template[i]
            if char in "([":
                inner, i = parse(i + 1, ")" if char == "(" else "]")
                if char == "[":
                    inner = inner + [""]
                current = [a + b for a in current for b in inner]
            elif char == "|":
                options += current
                current = [""]
                i += 1
            else:
                current = [a + char for a in current]
                i += 1
        return options + current, i + 1

    return {" ".join(s.split()) for s in parse(0, "")[0]}


def intent_pattern(lang, name):
    """A regex that matches each sentence of an .intent file; {name} is free."""
    sentences = set()
    for line in lines(LOCALE / lang / "intents" / f"{name}.intent"):
        sentences |= expand(line)
    return re.compile("|".join(re.escape(s).replace(r"\{name\}", ".+") for s in sentences))


def end_words(lang):
    return lines(LOCALE / lang / "intents" / "stop_keyword.voc")


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if unicodedata.category(c) != "Mn" and c not in "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")


def has_end_word(sentence, lang="en-US"):
    return any(re.search(rf"\b{re.escape(plain(w))}\b", plain(sentence), re.I) for w in end_words(lang))


def rows(path, header):
    """The body rows of the table whose header line starts with `header`."""
    out, inside = [], False
    for line in read(path).splitlines():
        if line.startswith(header):
            inside = True
        elif inside and line.startswith("|"):
            if not set(line) <= set("|- "):
                out.append([c.strip() for c in line.strip("|").split("|")])
        elif inside:
            break
    check(bool(out), f"{path}: no table '{header}'")
    return out


langs = sorted(p.name for p in LOCALE.iterdir() if p.is_dir())
start = intent_pattern("en-US", "start_dictation")
stop = intent_pattern("en-US", "stop_dictation")
dialogs = {p.stem: lines(p) for p in (LOCALE / "en-US" / "dialogs").glob("*.dialog")}

# README: "What to say"
for said, result, answers in rows("README.md", "| You say |"):
    sentence = re.match(r'"([^"]+)"', said).group(1)
    check(bool(start.fullmatch(sentence) or stop.fullmatch(sentence)), f"README: unknown sentence {sentence}")
    if start.fullmatch(sentence):
        expected = dialogs["start"]
    elif "during a dictation" in said:
        expected = dialogs["stop"] if has_end_word(sentence) else []
    else:
        expected = dialogs["not_dictating"]
    check(re.findall(r'"([^"]+)"', answers) == expected, f"README: wrong answer for {sentence}")
    if start.fullmatch(sentence):
        title = re.search(r" (?:named|as|for|name) (.+)$", sentence)
        expected = "A dictation starts." + (f" The file is `{title.group(1)}.txt`." if title else "")
        check(result == expected, f"README: wrong result for {sentence}")
    if "during a dictation" in said:
        check(has_end_word(sentence) == ("dictation ends" in result), f"README: wrong result for {sentence}")

readme = read("README.md")
quoted = re.search(r"contains the word (.+?) ends it", readme).group(1)
check(re.findall(r'"([^"]+)"', quoted) == end_words("en-US"), "README: en-US end words differ")
for sentence, lang in re.findall(r'"([^"]+)" \(([a-z]{2}-[A-Z]{2})\)', readme):
    check(bool(intent_pattern(lang, "start_dictation").fullmatch(sentence)), f"README: {lang} '{sentence}'")
for path in ("README.md", "docs/index.md"):
    check(f"{len(langs)} languages" in read(path), f"{path}: language count is not {len(langs)}")

# voice-commands.md
page = "docs/voice-commands.md"
for said, file_name in rows(page, "| You say | File name |"):
    sentence = said.strip('"')
    check(bool(start.fullmatch(sentence)), f"{page}: not a start sentence: {sentence}")
    title = re.search(r" (?:named|as|for|name) (.+)$", sentence)
    expected = f"`{title.group(1)}.txt`" if title else "the time of the start"
    check(file_name == expected, f"{page}: wrong file name for {sentence}")

for said, during, idle in rows(page, "| You say | During a dictation |"):
    sentence = said.strip('"')
    check(bool(stop.fullmatch(sentence)), f"{page}: not a stop sentence: {sentence}")
    expected = "ends it" if has_end_word(sentence) else "goes into the note"
    check(during == expected, f"{page}: '{sentence}' {expected}")
    check(idle.strip('"') in dialogs["not_dictating"], f"{page}: not_dictating dialog differs")

answered = re.search(r"^The skill answers (.+)\.$", read(page), re.M)
check(bool(answered) and re.findall(r'"([^"]+)"', answered.group(1)) == dialogs["start"], f"{page}: start dialog differs")

table = rows(page, "| Language |")
listed = []
for lang, sentence, words in table:
    if sentence == "not supported":
        check(lang not in langs, f"{page}: {lang} is in locale/")
        continue
    listed.append(lang)
    check(lang in langs, f"{page}: {lang} has no locale folder")
    if lang not in langs:
        continue
    check(bool(intent_pattern(lang, "start_dictation").fullmatch(sentence)), f"{page}: {lang} '{sentence}'")
    check(re.findall(r"`([^`]+)`", words) == end_words(lang), f"{page}: {lang} end words differ")
check(sorted(listed) == langs, f"{page}: languages differ from locale/")

titles = lines(LOCALE / "en-US" / "intents" / "name.entity")
for title in ("shopping list", "journal"):
    check(title in titles and f'"{title}"' in read(page), f"{page}: example title {title}")

# dictation.md and the configuration table of the README
source = read("__init__.py")
tree = ast.parse(source)
defaults = {}
for node in ast.walk(tree):
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get"
            and isinstance(node.func.value, ast.Name) and node.func.value.id == "listener_config"):
        defaults[f"listener.{node.args[0].value}"] = str(node.args[1].value).lower()
table = {key.strip("`"): default.strip("`") for key, default, _ in rows("README.md", "| Key |")}
check(table == defaults, f"README: keys {table} differ from the source {defaults}")

page = "docs/dictation.md"
func = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "default_listen_mode")
node = next(n for n in func.body if isinstance(n, ast.If))
order = []
while isinstance(node, ast.If):
    order.append((node.test.args[0].value, node.body[0].value.value))
    node = node.orelse[0]
order.append(("both", node.value.value))
table = [(re.search(r"continuous_listen|hybrid_listen|both", cfg).group(), mode.strip("`"))
         for cfg, mode in rows(page, "| Configuration |")]
check(table == order, f"{page}: mode rows differ from {order}")
for key, _, effect in rows("README.md", "| Key |"):
    mode = dict(order).get(key.strip("`").removeprefix("listener."))
    check(f"returns to {mode} mode" in effect, f"README: wrong effect for {key}")
for key in defaults:
    check(f"`{key}`" in read(page), f"{page}: key {key} missing")

sent = set(re.findall(r'"(recognizer_loop:[\w.]+)"', source))
table = {row[0].strip("`") for row in rows(page, "| Message |")}
check(table == sent, f"{page}: messages {table} differ from {sent}")
start_mode = re.search(r'\{"mode": "(\w+)"\}', source).group(1)
for _, _, data in rows(page, "| Message |"):
    check(re.findall(r"`(\w+)`", data) == ["mode", start_mode] + [mode for _, mode in order], f"{page}: modes differ")

with (ROOT / "pyproject.toml").open("rb") as f:
    skill_id = next(iter(tomllib.load(f)["project"]["entry-points"]["ovos.plugin.skill"]))
check(f"`{skill_id}`" in read(page), f"{page}: skill ID is not {skill_id}")
check(json.loads(read("locale/en-US/skill.json"))["skill_id"] == skill_id, "skill.json: skill ID differs")
check("/Documents/dictations" in source and "~/Documents/dictations/" in read(page), f"{page}: folder differs")
check(dialogs["already_dictating"][0] in read(page), f"{page}: already_dictating dialog differs")
answered = re.search(r'The skill answers "([^"]+)" and writes the file', read(page))
check(bool(answered) and [answered.group(1)] == dialogs["not_dictating"], f"{page}: not_dictating answer differs")

for error in errors:
    print("DIFF:", error)
print(f"locales: {len(langs)}, comparisons: {compared}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
