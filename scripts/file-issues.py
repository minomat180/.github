#!/usr/bin/env python3
"""File issue drafts with gh. Usage: file-issues.py OWNER/REPO DRAFTS_DIR THEME [THEME ...]

A draft is `NN-slug.md`: header lines TITLE / TYPE / LABELS, a `---` line, then the body.
`00-tracking.md` in a theme becomes the parent; the others become its sub-issues. Draft file names
mentioned in a body are replaced by the issue numbers at the end. Safe to run again: created
issues are recorded in DRAFTS_DIR/filed.json and skipped.
"""
import json, pathlib, re, subprocess, sys, time

repo, root, themes = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3:]
state_file = root / "filed.json"
filed = json.loads(state_file.read_text()) if state_file.exists() else {}


def parse(path):
    head, body = path.read_text().split("\n---\n", 1)
    h = dict(line.split(": ", 1) for line in head.strip().splitlines())
    return h["TITLE"].strip(), h["TYPE"].strip(), [x.strip() for x in h["LABELS"].split(",")], body.strip() + "\n"


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"gh {' '.join(args[:3])} failed: {r.stderr.strip()}")
    return r.stdout.strip()


for theme in themes:
    files = sorted((root / theme).glob("[0-9][0-9]-*.md"))
    parent = filed.get(f"{theme}/00-tracking.md")
    for f in files:
        key = f"{theme}/{f.name}"
        if key in filed:
            continue
        title, typ, labels, body = parse(f)
        tmp = root / ".body.md"
        tmp.write_text(body)
        args = ["issue", "create", "-R", repo, "--title", title, "--body-file", str(tmp), "--type", typ]
        for l in labels:
            args += ["--label", l]
        if parent and f.name != "00-tracking.md":
            args += ["--parent", str(parent)]
        url = gh(*args)
        n = int(url.rstrip("/").rsplit("/", 1)[1])
        filed[key] = n
        if f.name == "00-tracking.md":
            parent = n
        state_file.write_text(json.dumps(filed, indent=1))
        print(f"#{n} {key}: {title}")
        time.sleep(2)

# second pass: draft file names in bodies -> issue numbers
for theme in themes:
    for f in sorted((root / theme).glob("[0-9][0-9]-*.md")):
        _, _, _, body = parse(f)
        new = body
        for key, n in filed.items():
            t, name = key.split("/")
            if t == theme:
                new = new.replace(f"`{name}`", f"#{n}").replace(name, f"#{n}")
            new = new.replace(f"`{key}`", f"#{n}").replace(key, f"#{n}")
        if new != body:
            tmp = root / ".body.md"
            tmp.write_text(new)
            gh("issue", "edit", str(filed[f"{theme}/{f.name}"]), "-R", repo, "--body-file", str(tmp))
            print(f"linked #{filed[f'{theme}/{f.name}']}")
            time.sleep(1)
