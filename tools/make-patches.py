# Writes Kandro78-G1RUnofficialPatch/ScriptPatches/<file>.patch (unified diffs) from fixes.py FIXES, and the
# same for the optional tweaks mod from TWEAKS, applied against the game's own scripts. Only the patches go
# into the mods, never copies of game files.
# Run: python -I tools/make-patches.py   (fails if an "old" snippet is not found exactly as often as expected;
# nothing is written then, so a failed run never leaves half a patch set behind)
import difflib, importlib.util, pathlib, shutil, sys

sys.dont_write_bytecode = True  # no __pycache__ next to fixes.py

ROOT = pathlib.Path(__file__).resolve().parent.parent
GAME_SCRIPT = pathlib.Path(r"G:\SteamLibrary\steamapps\common\Gothic 1 Remake\G1R\Script")
MODS = {"FIXES": "Kandro78-G1RUnofficialPatch", "TWEAKS": "Kandro78-G1RUnofficialPatchTweaks"}

spec = importlib.util.spec_from_file_location("fixes", ROOT / "tools" / "fixes.py")
fixes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixes)

def build(fix_list):
    """{game file: (patch name, patch bytes, number of edits)}"""
    by_file = {}
    for fix in fix_list:
        for rel, old, new, *count in fix["edits"]:
            by_file.setdefault(rel, []).append((fix["id"], old, new, count[0] if count else 1))

    patches = {}
    for rel, edits in by_file.items():
        # LF like the official G1R-Modkit repo (git diff output); the installed files are CRLF
        src = (GAME_SCRIPT / rel).read_bytes().decode("utf-8").replace("\r\n", "\n")
        text = src
        for fid, old, new, want in edits:
            n = text.count(old)
            if n != want:
                sys.exit(f"{fid}: snippet found {n}x (expected {want}x) in {rel}")
            text = text.replace(old, new)
        # paths relative to G1R\Script; "a/Script/..." as in the modkit docs is silently skipped (tested 2026-11-03)
        name = rel.replace("\\", "/")
        diff = difflib.unified_diff(src.splitlines(True), text.splitlines(True), "a/" + name, "b/" + name, n=3)
        # flat: the docs only show ScriptPatches/<name>.patch
        patches[rel] = (pathlib.Path(rel).stem + ".patch", "".join(diff).encode("utf-8"), len(edits))
    return patches

def cards_need_meeting():
    """Tweak for Shifroval 139, one edit per character card: its "dead" entry only unlocks for a hero who already
    has another entry of that card. Vanilla unlocks it for everyone, so cards of people never met appear."""
    import re
    edits = []
    for f in sorted((GAME_SCRIPT / "Story" / "G1R" / "Document" / "Misc").glob("Document_Glossary_*.as")):
        text = f.read_bytes().decode("utf-8").replace("\r\n", "\n")
        segments = re.findall(r"class (UDocumentSegment_Glossary_\w+) : UDocumentSegment\n        \{(.*?)\n        \}", text, re.S)
        own = [name for name, body in segments if "AutoEvaluateUnlockFor" not in body]
        dead = [body for name, body in segments if name.endswith("_Dead") and "AutoEvaluateUnlockFor" in body]
        if len(dead) != 1 or not own:
            continue
        who = r'AGothicCharacterState::FindByUniqueName\(n"\w+"\)'
        plain = who + r' != nullptr && ' + who + r'\.IsEveryoneOfThisKindDead\(\)'
        # second form: the Fire Mages, who are removed from the world instead of killed. Syra and Silas have
        # a story condition after the "||" (escape plan, body found) and stay as they are.
        m = re.search(r'                return (' + plain + r'|\(' + plain + r'\) \|\| \(!IsCharacterInWorld\(' + who + r'\)\));\n', dead[0])
        if not m or text.count(m.group(0)) != 1:
            continue
        known = " || ".join(f"UDocument::IsSegmentUnlockedByReader(Reader, {name})" for name in own)
        cond = f"({m.group(1)})" if "||" in m.group(1) else m.group(1)
        edits.append((str(f.relative_to(GAME_SCRIPT)), m.group(0), f"                return ({known}) && {cond};\n"))
    # a card whose check has an unknown form is skipped without a word (how the Fire Mages were missed)
    assert len(edits) >= 150, f"cards-need-meeting: only {len(edits)} cards matched, did the game's card files change?"
    return {"id": "cards-need-meeting", "desc": "A character card's \"dead\" entry only appears once you have that card", "edits": edits}

def card_entries():
    """Script file for the save repair UPCardEntries::StartLeftOut: every card "Unlock" quest with the entry
    quests its HandleQuestSucceeded starts. In saves where the Unlock quest succeeded long ago the entries were
    never started (seen 2026-11-10 in a chapter 5 save and in the test save: unlock succeeded, entries not
    started), so those cards never get their extra entries."""
    import re
    lines = []
    for f in sorted((GAME_SCRIPT / "Story" / "G1R" / "Quest").glob("Quest_*Unlock.as")):
        text = f.read_bytes().decode("utf-8")
        entries = re.findall(r"Quest::(\w+)\.StartQuest\(\);", text)
        m = re.search(r"class UQuest_(\w+) : UG1RQuest", text)
        if m and entries:
            lines += [f"        Start(G1R::Quest::{m.group(1)}, G1R::Quest::{e});" for e in entries]
    assert len(lines) > 50, "card unlock quests not found: did the game's quest files change?"
    head = [
        "// Generated by tools/make-patches.py from the game's card unlock quests. Do not edit.",
        "#ifdef WITH_STORY_G1R",
        "namespace UPCardEntries",
        "{",
        "    void Start(UQuest Unlock, UQuest Entry)",
        "    {",
        "        if (Unlock != nullptr && Entry != nullptr && Unlock.HasSucceeded() && !Entry.HasBeenStarted())",
        "            Entry.StartQuest();",
        "    }",
        "",
        "    void StartLeftOut()",
        "    {",
    ]
    return "\n".join(head + lines + ["    }", "}", "#endif", ""])

fixes.TWEAKS.append(cards_need_meeting())
built = {mod: build(getattr(fixes, name)) for name, mod in MODS.items()}
both = set(built[MODS["FIXES"]]) & set(built[MODS["TWEAKS"]])
if both:
    sys.exit(f"tweaks and patch both edit {sorted(both)}: two mods patching one file is untested")
for mod, patches in built.items():
    names = [p[0] for p in patches.values()]
    assert len(names) == len(set(names)), f"{mod}: two game files share a patch name"
    out = ROOT / mod / "ScriptPatches"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for name, data, edits in patches.values():
        (out / name).write_bytes(data)
        print(f"{(out / name).relative_to(ROOT)}  ({edits} edit(s))")
(ROOT / MODS["FIXES"] / "Script" / "UnofficialPatch" / "UPCardEntries.as").write_text(card_entries(), encoding="utf-8", newline="\n")


# Reads the game's text cache. Not in the public repository, which therefore keeps the text file as released.
LOCTEXT = ROOT.parent / "shared" / "loctext.py"


def text_fixes():
    """The patch's text file: every language of each corrected key (the game's current text, with the
    corrections from fixes.TEXT_FIXES laid over it). See the note at TEXT_FIXES for why all languages."""
    spec = importlib.util.spec_from_file_location("loctext", LOCTEXT)
    loctext = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, ["loctext"]  # the module prints its usage and exits when run without a key
    try:
        spec.loader.exec_module(loctext)
    except SystemExit:
        pass
    sys.argv = argv
    quote = lambda t: '"' + t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    out = ["# Generated by tools/make-patches.py from tools/fixes.py TEXT_FIXES and the game's texts. Do not edit.",
           "# Translations other than English are AI-written."]
    for key, (why, fixed) in fixes.TEXT_FIXES.items():
        found = [texts for k, texts in loctext.lookup(key, ".*") if k == key.lower()]
        if len(found) != 1:
            sys.exit(f"text fix {key}: the game has {len(found)} entries with this key")
        texts = {**found[0], **fixed}
        missing = set(fixed) - set(found[0])
        if missing:
            sys.exit(f"text fix {key}: the game has no text for {sorted(missing)}")
        out += ["", "# " + why, key + ":"] + [f"  {lang}: {quote(text)}" for lang, text in sorted(texts.items())]
    return "\n".join(out) + "\n"


text_file = ROOT / MODS["FIXES"] / "Story" / "Conversation" / "text" / "fixes.textdb.yaml"
if LOCTEXT.exists():
    text_file.parent.mkdir(parents=True, exist_ok=True)
    text_file.write_text(text_fixes(), encoding="utf-8", newline="\n")
else:
    print(f"{text_file.relative_to(ROOT)} left as it is: {LOCTEXT.name} is not here")
