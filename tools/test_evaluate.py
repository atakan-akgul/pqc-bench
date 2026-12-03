#!/usr/bin/env python3
"""evaluate.py eşleştirme kuralları için birim testi (gerçek dosyalardaki satırlar okunarak)."""
import importlib.util, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ev", ROOT / "tools" / "evaluate.py")
ev = importlib.util.module_from_spec(spec); spec.loader.exec_module(ev)
R = "src/main/resources/"; Y = R + "application.yml"

def ln(f, pat):
    L = (ROOT / f).read_text(encoding="utf-8").split("\n")
    return [i + 1 for i, l in enumerate(L) if re.search(pat, l)][0]

CHECKS = [
    (Y, r"^\s+ciphers:", "C-TLS-01"), (Y, r"ssl.cipher.suites", "C-KAF-03"), (Y, r"protocol: SSL", "C-KAF-01"),
    (Y, r"^\s+jws-algorithms: RS256", "C-OA-01"), (Y, r"# jws-algorithms: PS512", "N-02"), (Y, "backoff-algorithm", "N-08"),
    (Y, "name: pqc-bench", None),
    (R + "application-legacy.properties", "server.ssl.ciphers", "C-TLS-02"),
    (R + "application-bundle.yml", "bundle: web-server", "C-TLS-04"), (R + "application-bundle.yml", "private-key", "C-TLS-04"),
    (R + "application-bundle.yml", "bundle: kafka-client", "C-KAF-04"), (R + "application-bundle.yml", "root-ca.crt", "C-KAF-04"),
    (R + "application-dev.yml", "enabled: false", "N-01"), (R + "application-idp.yml", "jwk-set-uri", "C-OA-02"),
    (R + "application-notify.yml", "sasl.mechanism", "C-KAF-02"),
    ("src/main/java/org/pqcbench/library/JjwtCases.java", r"signWith\(kp.getPrivate\(\), Jwts.SIG.RS256\)", "L-JJWT-01"),
    ("src/main/java/org/pqcbench/negative/NegativeCases.java", r"Cipher c = Cipher", "N-07"),
]
FILES = [(R + "tls/ec/server-ec.key", "F-02"), (R + "tls/ca/root-ca.crt", "F-01"), (R + "tls/p12/server.p12", "F-03")]

regions = ev.case_regions(ev.load_labels())
bad = 0
for f, pat, want in CHECKS:
    got = ev.match({"file": f, "line": ln(f, pat)}, regions)
    if got != want:
        bad += 1; print(f"HATA: {f}:{pat} -> {got}, beklenen {want}")
for f, want in FILES:
    got = ev.match({"file": f, "line": None}, regions)
    if got != want:
        bad += 1; print(f"HATA: {f} -> {got}, beklenen {want}")
print(f"{len(CHECKS) + len(FILES)} kontrol, {bad} hata")
sys.exit(1 if bad else 0)
