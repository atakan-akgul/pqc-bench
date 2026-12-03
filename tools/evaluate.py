#!/usr/bin/env python3
"""Bir veya birden fazla CBOM'u (CycloneDX 1.6/1.7) benchmark etiketleriyle karşılaştırır.

Kullanım: python3 tools/evaluate.py <cbom.json> [<cbom2.json> ...]
Birden fazla CBOM verilirse bulgular birleştirilir (ör. Hyperion + Theia, ya da CBOMkit + pqplan).

Eşleştirme kuralları (README'de de yazılıdır):
- Java: bulgu, işaretçiyi içeren metodun (Javadoc dahil) satır aralığına düşüyorsa.
- YAML: işaretli satır + ondan daha fazla girintili alt satırlar.
- Properties: tam satır işaret yorumundan sonraki ilk boş satıra kadar.
- Bir vakanın birden fazla işaretçisi olabilir; bölgelerin birleşimi kullanılır.
- Bölgeler iç içe ise bulgu en küçük (en özel) bölgeye atanır.
- Kriptografik dosya vakaları: dosya yolu, etiketteki dizinin altındaysa.
- Bağımlılık vakaları: CBOM'daki kütüphane (library/framework) bileşenlerinin adı/purl'ü.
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

def java_region(lines, line):
    i = 0
    while i < len(lines):
        if METHOD_RE.match(lines[i]) and "class " not in lines[i]:
            k = i - 1
            while k >= 0 and lines[k].strip().startswith(("*", "/**", "@")):
                k -= 1
            depth, opened, j = 0, False, i
            while j < len(lines):
                depth += lines[j].count("{") - lines[j].count("}")
                opened = opened or "{" in lines[j]
                if opened and depth <= 0:
                    break
                j += 1
            if k + 2 <= line <= j + 1:
                return (k + 2, j + 1)
            i = j + 1
        else:
            i += 1
    return (line, line)

def indent(s):
    return len(s) - len(s.lstrip(" "))

def yaml_region(lines, line):
    base = lines[line - 1]
    if base.strip().startswith("#"):  # yalnızca yorum satırı (ör. N-02): bölge o satır
        return (line, line)
    end = line
    for n in range(line, len(lines)):
        s = lines[n]
        if not s.strip() or s.strip().startswith("#"):
            continue
        if indent(s) > indent(base):
            end = n + 1
        else:
            break
    return (line, end)

def properties_region(lines, line):
    end = line
    for n in range(line, len(lines)):
        if not lines[n].strip():
            break
        end = n + 1
    return (line, end)

def case_regions(cases):
    """vaka_id -> [(dosya_veya_dizin, başlangıç, bitiş)]; dizinler için (yol, None, None)."""
    regions = defaultdict(list)
    for c in cases:
        if not c.get("implemented"):
            continue
        if c.get("category") == "artifact":
            regions[c["id"]].append((c["file"], None, None))
            continue
        if not c.get("marker"):
            continue
        f = ROOT / c["file"]
        if not f.is_file():
            continue
        lines = f.read_text(encoding="utf-8").split("\n")
        for n, l in enumerate(lines):
            if re.search(rf"CASE {re.escape(c['id'])}\b", l):
                line = n + 1
                if f.suffix == ".java":
                    r = java_region(lines, line)
                elif f.suffix in (".yml", ".yaml"):
                    r = yaml_region(lines, line)
                elif f.suffix == ".properties":
                    r = properties_region(lines, line)
                else:
                    r = (line, line)
                regions[c["id"]].append((c["file"], r[0], r[1]))
    return regions

def findings(cbom_paths):
    out, libs = [], []
    for p in cbom_paths:
        bom = json.load(open(p, encoding="utf-8"))
        for comp in bom.get("components") or []:
            if comp.get("type") in ("library", "framework"):
                libs.append(f"{comp.get('group', '')}:{comp.get('name', '')} {comp.get('purl', '')}")
                continue  # bağımlılıklar satır bölgeleriyle değil, DEP_KEYS ile eşleştirilir
            for o in ((comp.get("evidence") or {}).get("occurrences") or []):
                loc = re.sub(r"^\./", "", o.get("location") or "")
                out.append({"name": comp.get("name"), "file": loc, "line": o.get("line")})
    return out, libs

DEP_KEYS = {"P-01": "jjwt", "P-02": "nimbus-jose-jwt", "P-03": "bcprov", "P-04": "kafka-clients",
            "P-05": "spring-boot", "N-05": "bcpkix"}

def match(f, regions):
    best, best_size = None, None
    for cid, regs in regions.items():
        for (path, a, b) in regs:
            if a is None:  # dizin (kriptografik dosya vakası)
                if f["file"].startswith(path) or ("/" + path) in ("/" + f["file"]):
                    size = 10**6
                else:
                    continue
            else:
                if not f["file"].endswith(path):
                    continue
                ln = f["line"] if isinstance(f["line"], int) else None
                if ln is None or not (a <= ln <= b):
                    continue
                size = b - a
            if best_size is None or size < best_size:
                best, best_size = cid, size
    return best

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cases = load_labels()
    regions = case_regions(cases)
    fnd, libs = findings(args)
    by_case, unmatched = defaultdict(list), []
    for f in fnd:
        cid = match(f, regions)
        (by_case[cid].append(f) if cid else unmatched.append(f))
    for cid, key in DEP_KEYS.items():
        for n in libs:
            if key in n:
                by_case[cid].append({"name": n.strip(), "file": "pom.xml", "line": None})

    pos = [c for c in cases if c.get("positive") and c.get("implemented")]
    neg = [c for c in cases if not c.get("positive") and c.get("implemented")]
    print(f"Bulgu (occurrence): {len(fnd)} · vakaya eşlenen: {len(fnd) - len(unmatched)} · eşlenmeyen: {len(unmatched)}\n")
    per_cat = defaultdict(lambda: [0, 0])
    print("| Vaka | Kategori | Bulundu | Bulgular |\n|---|---|---|---|")
    for c in pos:
        hit = bool(by_case.get(c["id"]))
        per_cat[c["category"]][0] += hit
        per_cat[c["category"]][1] += 1
        names = ", ".join(sorted({str(f["name"]) for f in by_case.get(c["id"], [])}))
        print(f"| {c['id']} | {c['category']} | {'✅' if hit else '❌'} | {names} |")
    tp = sum(1 for c in pos if by_case.get(c["id"]))
    fp_cases = [c["id"] for c in neg if by_case.get(c["id"])]
    print("\n| Kategori | Recall |\n|---|---|")
    for cat, (h, n) in per_cat.items():
        print(f"| {cat} | {h}/{n} = {h / n:.2f} |")
    print(f"| **toplam** | {tp}/{len(pos)} = {tp / len(pos):.2f} |")
    # Vaka düzeyinde precision: bulunan pozitif vakalar / (bulunan pozitif + bulgu alan negatif + eşlenmeyen bulgu dosya-satırları)
    stray = len({(f["file"], f["line"]) for f in unmatched})
    denom = tp + len(fp_cases) + stray
    prec = tp / denom if denom else 0.0
    print(f"\nNegatif vakalarda bulgu: {len(fp_cases)}/{len(neg)} {fp_cases}")
    print(f"Eşlenmeyen bulgu konumu (dosya+satır): {stray}")
    print(f"Vaka düzeyinde precision: {tp}/{denom} = {prec:.2f}")
    if unmatched:
        print("\nEşlenmeyen bulgular:")
        for f in unmatched:
            print(f"  - {f['name']} @ {f['file']}:{f['line']}")

if __name__ == "__main__":
    main()
