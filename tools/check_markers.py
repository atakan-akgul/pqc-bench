#!/usr/bin/env python3
"""Tutarlılık denetimi: labels.yaml'da 'implemented: true' olan her vakanın işaretçisi (CASE <id>)
belirtilen dosyada bulunmalı; koddaki her işaretçinin de labels.yaml'da karşılığı olmalı."""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
text = (root / "expected" / "labels.yaml").read_text(encoding="utf-8")
entries = re.split(r"\n  - id: ", text)[1:]
labels = {}
for e in entries:
    cid = e.split("\n", 1)[0].strip()
    f = re.search(r'\n    file: "([^"]*)"', e)
    impl = "implemented: true" in e
    has_marker = "\n    marker:" in e
    labels[cid] = (f.group(1) if f else None, impl, has_marker)

errors = []
for cid, (f, impl, has_marker) in labels.items():
    if not impl or not has_marker:
        continue
    p = root / f
    if not p.is_file():
        errors.append(f"{cid}: dosya yok: {f}")
    elif not re.search(rf"CASE {re.escape(cid)}\b", p.read_text(encoding="utf-8")):
        errors.append(f"{cid}: işaretçi bulunamadı: {f}")

found = set()
for p in list(root.glob("src/**/*")) + [root / "pom.xml"]:
    if p.is_file() and p.suffix in {".java", ".yml", ".yaml", ".properties", ".xml"}:
        for m in re.finditer(r"CASE ([A-Z]+(?:-[A-Z0-9]+)+)", p.read_text(encoding="utf-8")):
            found.add(m.group(1))
for cid in sorted(found - set(labels)):
    errors.append(f"{cid}: kodda var ama labels.yaml'da yok")

impl_n = sum(1 for v in labels.values() if v[1])
print(f"etiket: {len(labels)}, yazılmış: {impl_n}, koddaki işaretçi: {len(found)}")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("tutarlı")
