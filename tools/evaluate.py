#!/usr/bin/env python3
"""Bir CBOM'u (CycloneDX 1.6/1.7) benchmark etiketleriyle karşılaştırır.

Kullanım: python3 tools/evaluate.py <cbom.json> [<cbom2.json> ...] [--name ETİKET]
Birden fazla CBOM verilirse bulgular birleştirilir (ör. Hyperion + Theia).

Eşleştirme kuralı (README): Bir bulgu (evidence.occurrences[].location + line), işaretçiyi içeren
metodun satır aralığına düşüyorsa o vakayı bulmuş sayılır. Konfigürasyon/dosya vakaları için
dosya düzeyinde eşleştirme yapılır (dosyada tek vaka varsa) veya satır işaretçisine en yakın blok.
"""
import json, pathlib, re, sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent

def load_labels():
    text = (ROOT / "expected" / "labels.yaml").read_text(encoding="utf-8")
    cases = []
    for block in re.split(r"\n  - id: ", text)[1:]:
        lines = block.split("\n")
        c = {"id": lines[0].strip()}
        for l in lines[1:]:
            m = re.match(r"    (\w+): (.*)$", l)
            if m:
                v = m.group(2).strip()
                if v.startswith('"') and v.endswith('"'):
                    v = v[1:-1]
                c[m.group(1)] = {"true": True, "false": False, "null": None}.get(v, v)
        cases.append(c)
    return cases

METHOD_RE = re.compile(r"^\s*(public|protected|private|static|\s)+[\w<>\[\], ?]+\s+\w+\s*\([^;]*$")

def method_ranges(path):
    """Java dosyasındaki metodların (başlangıç, bitiş) satır aralıkları (1 tabanlı), basit süslü parantez sayımıyla."""
    src = path.read_text(encoding="utf-8").split("\n")
    ranges, i = [], 0
    while i < len(src):
        if METHOD_RE.match(src[i]) and "class " not in src[i]:
            start, depth, opened, j = i, 0, False, i
            # Metodun Javadoc'unu da aralığa kat (Javadoc işaretçili vakalar için).
            k = i - 1
            while k >= 0 and (src[k].strip().startswith("*") or src[k].strip().startswith("/**") or src[k].strip().startswith("@")):
                k -= 1
            doc_start = k + 1
            while j < len(src):
                depth += src[j].count("{") - src[j].count("}")
                opened = opened or "{" in src[j]
                if opened and depth <= 0:
                    break
                j += 1
            ranges.append((doc_start + 1, j + 1))
            i = j + 1
        else:
            i += 1
    return ranges

def case_regions(cases):
    """Her vaka için (dosya, satır_başı, satır_sonu)."""
    regions = {}
    for c in cases:
        if not c.get("implemented") or not c.get("marker"):
            continue
        f = ROOT / c["file"]
        if not f.is_file():
            continue
        lines = f.read_text(encoding="utf-8").split("\n")
        hit = [n + 1 for n, l in enumerate(lines) if re.search(rf"CASE {re.escape(c['id'])}\b", l)]
        if not hit:
            continue
        line = hit[-1]
        if f.suffix == ".java":
            for (a, b) in method_ranges(f):
                if a <= line <= b:
                    regions[c["id"]] = (c["file"], a, b)
                    break
            else:
                regions[c["id"]] = (c["file"], line, line)
        else:
            regions[c["id"]] = (c["file"], line, line)
    return regions

def findings(cbom_paths):
    out = []
    for p in cbom_paths:
        bom = json.load(open(p, encoding="utf-8"))
        for comp in bom.get("components") or []:
            occs = (comp.get("evidence") or {}).get("occurrences") or []
            for o in occs:
                loc = (o.get("location") or "").lstrip("./")
                out.append({"name": comp.get("name"), "file": loc, "line": o.get("line"),
                            "asset": (comp.get("cryptoProperties") or {}).get("assetType")})
    return out

DEP_KEYS = {"P-01": "jjwt", "P-02": "nimbus-jose-jwt", "P-03": "bcprov", "P-04": "kafka-clients",
            "P-05": "spring-boot", "N-05": "bcpkix"}

def library_components(cbom_paths):
    """CBOM'daki kütüphane bileşenlerinin ad/purl metinleri (bağımlılık vakaları için)."""
    names = []
    for p in cbom_paths:
        bom = json.load(open(p, encoding="utf-8"))
        for comp in bom.get("components") or []:
            if comp.get("type") in ("library", "framework"):
                names.append(f"{comp.get('group', '')}:{comp.get('name', '')} {comp.get('purl', '')}")
    return names

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cases = load_labels()
    regions = case_regions(cases)
    fnd = findings(args)
    by_case = defaultdict(list)
    unmatched = []
    for f in fnd:
        matched = None
        for cid, (file, a, b) in regions.items():
            if f["file"].endswith(file) and isinstance(f["line"], int) and a <= f["line"] <= b:
                matched = cid
                break
            if f["file"].endswith(file) and not isinstance(f["line"], int) and a == b:
                matched = cid  # satırsız dosya bulgusu
        (by_case[matched].append(f) if matched else unmatched.append(f))

    libs = library_components(args)
    for cid, key in DEP_KEYS.items():
        for n in libs:
            if key in n:
                by_case[cid].append({"name": n.strip(), "file": "pom.xml", "line": None, "asset": "library"})
    pos = [c for c in cases if c.get("positive") and c.get("implemented")]
    neg = [c for c in cases if not c.get("positive") and c.get("implemented")]
    print(f"Bulgu (occurrence) sayısı: {len(fnd)} · vakaya eşlenen: {len(fnd) - len(unmatched)} · eşlenmeyen: {len(unmatched)}\n")
    per_cat = defaultdict(lambda: [0, 0])
    print("| Vaka | Kategori | Bulundu | Bulgular |")
    print("|---|---|---|---|")
    for c in pos:
        hit = bool(by_case.get(c["id"]))
        per_cat[c["category"]][0] += hit
        per_cat[c["category"]][1] += 1
        names = ", ".join(sorted({f["name"] for f in by_case.get(c["id"], [])}))
        print(f"| {c['id']} | {c['category']} | {'✅' if hit else '❌'} | {names} |")
    fp_cases = [c["id"] for c in neg if by_case.get(c["id"])]
    tp = sum(1 for c in pos if by_case.get(c["id"]))
    print("\n| Kategori | Recall |\n|---|---|")
    for cat, (h, n) in per_cat.items():
        print(f"| {cat} | {h}/{n} = {h / n:.2f} |")
    print(f"| **toplam** | {tp}/{len(pos)} = {tp / len(pos):.2f} |")
    print(f"\nNegatif vakalarda bulgu (yanlış pozitif vaka): {len(fp_cases)}/{len(neg)} {fp_cases}")
    if unmatched:
        print("\nHiçbir vakaya eşlenmeyen bulgular:")
        for f in unmatched:
            print(f"  - {f['name']} @ {f['file']}:{f['line']}")

if __name__ == "__main__":
    main()
