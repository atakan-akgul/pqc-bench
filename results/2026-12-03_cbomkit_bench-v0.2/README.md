# CBOMkit – benchmark v0.2, tam benchmark (3 Aralık 2026) — D3

- Benchmark: v0.2 (52/53 vaka; C-JDK-01 hariç)
- CBOMkit-action: commit 847c980, imaj `ghcr.io/cbomkit/cbomkit-action@sha256:7dfc905c614549fdb630d41a33b34a039af7f60c982501c6d74dfc63ef700512`
- CBOMkit-theia: commit 13a2b2c, `dir` modu (çıktı CycloneDX 1.7)
- Çalıştırma: GitHub Actions, ubuntu-latest, Temurin Java 25
- Değerlendirme: `python3 tools/evaluate.py <cbom.json>`

| Kategori | Hyperion | Hyperion + Theia |
|---|---|---|
| API (10) | 10/10 | 10/10 |
| Kütüphane (14) | 0/14 | 0/14 |
| Konfigürasyon (12) | 0/12 | 0/12 |
| Kriptografik dosya (3) | 0/3 | 3/3 (F-03 yalnızca "pkcs12-file", içerik bilinmiyor) |
| Bağımlılık (5) | 0/5 | 0/5 |
| **Toplam (44)** | **10/44 = 0.23** | **13/44 = 0.30** |
| Negatif vakalarda bulgu (8) | 0 | 0 |
| Vaka düzeyinde precision | 1.00 | 1.00 |

Ön kayıttaki tahminlerin tamamı tuttu.
