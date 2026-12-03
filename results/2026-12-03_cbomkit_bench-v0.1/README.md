# CBOMkit – benchmark v0.1 (3 Aralık 2026)

- Benchmark sürümü: v0.1 (34/53 vaka yazılı: API, kütüphane, bağımlılık, kod düzeyindeki negatifler)
- CBOMkit-action: commit 847c980, imaj `ghcr.io/cbomkit/cbomkit-action@sha256:7dfc905c614549fdb630d41a33b34a039af7f60c982501c6d74dfc63ef700512`
- CBOMkit-theia: commit 13a2b2c (dir modu; bu sürümde kriptografik dosya yok, çıktı boş)
- Çalıştırma: GitHub Actions, ubuntu-latest, Temurin Java 25
- Değerlendirme: `python3 tools/evaluate.py <cbom.json>` (eşleştirme kuralı README'de)

Sonuç: API 10/10, kütüphane 0/14, bağımlılık 0/5; negatif vakalarda yanlış pozitif 0/5.
