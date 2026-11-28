#!/usr/bin/env python3
"""import_wow.py --source DIR [--check]

Makes this goal's statements from the folder WrittenOnTheWallII of Formal Conjectures, and shows
that it made them the way it says. The statements there are graph conjectures of the program
Graffiti. They use graph invariants that Mathlib does not have and that Formal Conjectures
defines in its own library, so this goal carries copies of two kinds of file.

DIR is a checkout of https://github.com/google-deepmind/formal-conjectures at the commit PIN.

  Wow/Lib/<Name>.lean   a copy of FormalConjecturesForMathlib/Combinatorics/SimpleGraph/<Name>.lean,
                        for every file in LIB below (the definitions the statements use, and what
                        those files import from the same library)
  Wow/C<number>.lean    a copy of FormalConjectures/WrittenOnTheWallII/GraphConjecture<number>.lean,
                        for every number in selection.txt

Each copy is their file with these changes and no other:

  1. An import of their shared library, FormalConjecturesUtil, becomes an import of Mathlib and of
     every file in Wow/Lib.
  2. An import of one of their library's files becomes an import of this goal's copy of it, and an
     import of a part of Mathlib becomes an import of Mathlib.
  3. The attribute entries their library defines (category, AMS, formal_proof, question) are
     dropped. Any other attribute in the same list is kept.
  4. Every comment and docstring after the licence header is dropped: their comments quote
     outside sources under licences that do not fit this repository.
  5. A notice of these changes is put after the licence header, as the licence asks.

For every theorem tagged `research open` it writes a named statement in Wow/Statements.lean, a
manifest in proving-ground/problems/ and a line of PROBLEMS.md. The description of each statement
comes from words.toml, written by this goal's maintainer and not taken from the source.
Wow/Admissible.lean makes the build fail if a statement rests on an axiom the goal does not permit.

A theorem named in withdrawn.toml is left out, and listed in Wow/EXCLUDED.md with what that file
says: it was settled somewhere else, so it is no longer an open problem. A statement file with no
problem left is not copied.

With --check it writes nothing and fails if a file on disk differs from what it would write, or
if a file is there that it would not write.

Reads DIR, selection.txt, words.toml, withdrawn.toml and proving-ground/goal.toml. Writes only PROBLEMS.md and
under Wow/ and proving-ground/problems/. Runs nothing from DIR. Needs Python 3.11."""
import argparse, json, os, re, subprocess, sys, tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIN = "f606af160664c5a10952e9a957b100a1cd45bbeb"
PIN_DATE = "2026-11-27"
THEIR_URL = "https://github.com/google-deepmind/formal-conjectures"
LIB = ["Connectivity", "Degrees", "Domination", "Eccentricity", "Independence", "Induced", "LargestInducedTree", "PathCover", "VertexDistance"]
LIBDIR = "FormalConjecturesForMathlib/Combinatorics/SimpleGraph"
ATTRIBUTES = re.compile(r"@\[([^\]]*)\](\s*)")
THEIR_ATTRIBUTES = ("category", "AMS", "formal_proof", "question")
HEADER_END = "-/\n"
IMPORT = re.compile(r"^(public |public meta |meta )?import (\S+)[ \t]*$", re.M)
OPEN = re.compile(r"@\[([^\]]*\bcategory research open\b[^\]]*)\]\s*(?:theorem|lemma)\s+(\S+)")


def without_comments(text):
    """Lean text with every comment and docstring removed. Strings are left alone."""
    out, i, n = [], 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if text[i] == '"' and not (text[i - 1:i] == "'" and text[i + 1:i + 2] == "'"):
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1]); i = j + 1
        elif two == "--":
            while i < n and text[i] != "\n": i += 1
        elif two == "/-":
            depth, i = 1, i + 2
            while i < n and depth:
                if text[i:i + 2] == "/-": depth += 1; i += 2
                elif text[i:i + 2] == "-/": depth -= 1; i += 2
                else: i += 1
            if depth: sys.exit("a comment is never closed")
        else:
            out.append(text[i]); i += 1
    lines = [line.rstrip() for line in "".join(out).split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines))


def entries(inside):
    """The entries of an attribute list, split at commas that are not inside a string."""
    out, cur, quote = [], "", False
    for ch in inside:
        if ch == '"': quote = not quote
        if ch == "," and not quote:
            out.append(cur); cur = ""
        else:
            cur += ch
    return [e.strip() for e in out + [cur] if e.strip()]


def without_their_attributes(text):
    def one(m):
        all_ = entries(m.group(1)); kept = [e for e in all_ if e.split()[0] not in THEIR_ATTRIBUTES]
        if len(kept) == len(all_): return m.group(0)
        return "@[%s]%s" % (", ".join(kept), m.group(2)) if kept else ""
    return ATTRIBUTES.sub(one, text)


def copy(path, their_path, lib_imports):
    text = open(path, encoding="utf-8").read()
    if HEADER_END not in text or not text.startswith("/-") or "Apache License" not in text.split(HEADER_END, 1)[0]:
        sys.exit("%s has no licence header" % their_path)
    head, rest = text.split(HEADER_END, 1)
    code = without_comments(rest)
    seen = set()
    def imp(m):
        pre, mod = m.group(1) or "", m.group(2)
        if mod == "FormalConjecturesUtil": new = ["Mathlib"] + lib_imports
        elif mod.startswith("FormalConjecturesForMathlib.Combinatorics.SimpleGraph.") and mod.rsplit(".", 1)[1] in LIB: new = ["Wow.Lib." + mod.rsplit(".", 1)[1]]
        elif mod == "Mathlib" or mod.startswith("Mathlib."): new = ["Mathlib"]
        else: sys.exit("%s imports %s, which this tool does not carry" % (their_path, mod))
        out = [pre + "import " + n for n in new if n not in seen]; seen.update(new)
        return "\n".join(out)
    body = re.sub(r"\n{3,}", "\n\n", without_their_attributes(IMPORT.sub(imp, code))).strip("\n")
    note = ("\n/-\nThis file is a copy of %s from\n%s\nat commit %s, changed by tools/import_wow.py of this\n"
            "repository, and in no other way: imports of their shared library and of parts of Mathlib are imports of\n"
            "Mathlib and of this goal's copies, the attribute entries category, AMS, formal_proof and question are\n"
            "dropped, and every comment and docstring after the licence header is dropped. No statement and no\n"
            "definition is changed.\n-/\n") % (their_path, THEIR_URL, PIN)
    return head + HEADER_END + note + "\n" + body + "\n", code


def plan(source):
    numbers = [l.strip() for l in open(os.path.join(ROOT, "selection.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]
    files, theorems, settled = {}, [], []
    wpath = os.path.join(ROOT, "withdrawn.toml")
    withdrawn = tomllib.load(open(wpath, "rb")) if os.path.exists(wpath) else {}
    for name in LIB:
        rel = "%s/%s.lean" % (LIBDIR, name)
        files["Wow/Lib/%s.lean" % name], _ = copy(os.path.join(source, rel), rel, [])
    for n in numbers:
        rel = "FormalConjectures/WrittenOnTheWallII/GraphConjecture%s.lean" % n
        text, code = copy(os.path.join(source, rel), rel, ["Wow.Lib." + x for x in LIB])
        ns = re.search(r"^namespace (\S+)", code, re.M).group(1)
        kept = 0
        for m in OPEN.finditer(code):
            full = ns + "." + m.group(2).rstrip(":")
            if full in withdrawn:
                w = withdrawn[full]
                if sorted(w) != ["how", "when", "where"]: sys.exit("withdrawn.toml: %s needs exactly how, when and where" % full)
                settled.append((n, full, w))
            else:
                theorems.append((n, full)); kept += 1
        if kept: files["Wow/C%s.lean" % n] = text
    unmet = sorted(set(withdrawn) - {full for _, full, _ in settled})
    if unmet: sys.exit("withdrawn.toml names theorems that are not open theorems of a selected file: %s" % unmet)
    numbers = [n for n in numbers if "Wow/C%s.lean" % n in files]
    stm = ["import Wow.C%s" % n for n in numbers] + ["", "/-!", "# One named statement per problem", "",
           "Each is the type of a theorem that Formal Conjectures states and tags as open, taken by name, at the",
           "lowest universe: the vertices of the graph are a type in `Type`. Written by tools/import_wow.py.", "-/", ""]
    ids = []
    for n, full in theorems:
        pid = "c" + re.sub(r"[^a-z0-9]+", "_", full.split("GraphConjecture%s." % n, 1)[1].lower().replace("conjecture%s" % n, "", 1)).strip("_")
        pid = ("c%s_%s" % (n, pid[1:].strip("_"))).rstrip("_") if pid != "c" else "c%s" % n
        ids.append(pid)
        stm += ["abbrev WowGoal.%s.Statement : Prop := type_of%% @%s.{0}" % (pid, full), ""]
    files["Wow/Statements.lean"] = "\n".join(stm)
    words = tomllib.load(open(os.path.join(ROOT, "words.toml"), "rb"))
    goal = tomllib.load(open(os.path.join(ROOT, "proving-ground", "goal.toml"), "rb"))
    if sorted(words) != sorted(ids): sys.exit("words.toml must describe every problem and no other: missing %s, extra %s" % (sorted(set(ids) - set(words)), sorted(set(words) - set(ids))))
    if sorted(goal["roots"]) != sorted(ids): sys.exit("proving-ground/goal.toml must name every problem as a root, and no other")
    q = lambda x: json.dumps(x, ensure_ascii=False)
    table = ["# The problems", "", "Written by `tools/import_wow.py`. The descriptions are this goal's own, from `words.toml`: each says",
             "what the Lean statement says, and the Lean statement is what is judged. Every graph is finite and",
             "simple, and \"induces\" means: take those vertices and every edge of the graph between them.", "",
             "| Problem | Conjecture | Their theorem | In our words |", "| --- | --- | --- | --- |"]
    for pid, (n, full) in zip(ids, theorems):
        table.append("| `%s` | %s | `%s` | %s |" % (pid, n, full, words[pid]))
        files["proving-ground/problems/%s.toml" % pid] = "\n".join([
            "id = " + q(pid), 'kind = "settle"', "theorem = " + q("WowGoal." + pid), "statement = " + q("WowGoal.%s.Statement" % pid),
            'level = "open"', "places = 3", "uses = []", 'fidelity = "unreviewed"',
            "note = " + q("Prove it or refute it: its truth is not known to this goal. A refutation is one graph, with proofs of the values of the "
                          "invariants on it. The statement is `%s` of Formal Conjectures at the lowest universe: the vertices are a type in `Type`. "
                          "It is read here against Mathlib v4.36.0 and not against the Mathlib it was written for. The invariants are defined in Wow/Lib, "
                          "not in Mathlib: read them there. Its file is Wow/C%s.lean. It was tagged open on %s; look for a later result before you spend time." % (full, n, PIN_DATE)),
            "", "[source]", "id = " + q("E. DeLaVina, Written on the Wall II (conjectures of Graffiti.pc), conjecture %s" % n),
            "formal_conjectures = " + q("%s/blob/%s/FormalConjectures/WrittenOnTheWallII/GraphConjecture%s.lean" % (THEIR_URL, PIN, n)),
            "open_checked = " + q(PIN_DATE), "in_words = " + q(words[pid]),
            "in_words_by = " + q("this goal's maintainer, from the Lean statement and definitions; not the source's text"), ""])
    files["PROBLEMS.md"] = "\n".join(table) + "\n"
    out = ["# Left out", "", "Written by `tools/import_wow.py` from `withdrawn.toml`. These theorems were tagged open at the pinned commit",
           "and are not problems of this goal, because a proof or a refutation of the same Lean statement was published",
           "somewhere else.", ""]
    for n, full, w in settled: out.append("- `%s` (conjecture %s): %s on %s. See %s" % (full, n, w["how"], w["when"], w["where"]))
    if not settled: out.append("None.")
    files["Wow/EXCLUDED.md"] = "\n".join(out) + "\n"
    files["Wow/Admissible.lean"] = "\n".join([
        "import Wow.Statements", "import Lean", "", "open Lean Elab Command in",
        "/-- Fails if a named statement rests on an axiom outside the permitted ones. -/",
        'elab "#statements_rest_only_on_permitted_axioms " ids:ident* : command => do',
        "  let permitted := [``propext, ``Quot.sound, ``Classical.choice]",
        "  let mut bad : Array String := #[]",
        "  for id in ids do",
        "    let n ← liftCoreM <| realizeGlobalConstNoOverloadWithInfo id",
        "    for a in (← Lean.collectAxioms n) do",
        '      unless permitted.contains a do bad := bad.push s!"{n} rests on {a}"',
        '  unless bad.isEmpty do throwError "{bad.size} statements cannot be answered:\\n{"\\n".intercalate bad.toList}"',
        '  logInfo m!"{ids.size} statements rest only on the permitted axioms"', "",
        "#statements_rest_only_on_permitted_axioms"] + ["  WowGoal.%s.Statement" % i for i in ids] + [""])
    return files, ids


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    ap.add_argument("--source", required=True); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if os.path.isdir(os.path.join(a.source, ".git")):
        head = subprocess.run(["git", "-C", a.source, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    else:
        head = open(os.path.join(a.source, "COMMIT"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(a.source, "COMMIT")) else ""
    if head != PIN: sys.exit("DIR is at %r, and this goal is pinned to %s" % (head, PIN))
    files, ids = plan(a.source)
    on_disk = []
    for top in ("Wow", os.path.join("proving-ground", "problems")):
        for d, _, fs in os.walk(os.path.join(ROOT, top)):
            on_disk += [os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for f in fs]
    stray = sorted(p for p in on_disk if p not in files)
    if a.check:
        bad = [rel for rel, text in sorted(files.items()) if not os.path.exists(os.path.join(ROOT, rel)) or open(os.path.join(ROOT, rel), encoding="utf-8").read() != text]
        if bad or stray: sys.exit("differs from what the import would write: %s; not written by the import: %s" % (bad, stray))
        print("%d files are exactly what the import writes from commit %s: %d statements %s" % (len(files), PIN[:7], len(ids), ids)); return
    for rel, text in files.items():
        path = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(text)
    for p in stray: os.unlink(os.path.join(ROOT, p))
    print("wrote %d files: %d statements %s; removed %d" % (len(files), len(ids), ids, len(stray)))


if __name__ == "__main__":
    main()
