# pqc-bench

Spring Boot uygulamalarında kriptografi envanteri, önceliklendirme ve kuantum sonrası kriptografiye (PQC)
geçiş önerisi araçlarını değerlendirmek için açık bir benchmark. Bitirme tezi kapsamında hazırlanmaktadır.

- **Platform:** Spring Boot 4.2.0, Java 25, jjwt 0.13.0, bcprov-jdk18on 1.85.
- **Senaryo:** Hayalî bir "ödeme bildirim hizmeti". Hiçbir gerçek kurumun kodu veya verisi kullanılmamıştır.
- **Vakalar:** 45 pozitif (kriptografi var) + 8 negatif (kriptografi yok) vaka; beş kaynak türü:
  doğrudan API, üst seviye kütüphane, konfigürasyon, bağımlılık, kriptografik dosya.

## Yapı
| Yol | İçerik |
|---|---|
| `src/main/java/org/pqcbench/api/` | Doğrudan JCA/JSSE ve BouncyCastle kullanımları (kontrol grubu) |
| `src/main/java/org/pqcbench/library/` | jjwt, nimbus-jose-jwt, Spring Security kullanımları |
| `src/main/java/org/pqcbench/negative/` | Negatif vakalar |
| `src/main/resources/` | Konfigürasyon vakaları: `application.yml` ve profil dosyaları (`application-<profil>.yml/.properties`) |
| `src/main/resources/tls/` | Kriptografik dosya vakaları: `ca/` (F-01), `ec/` (F-02), `p12/` (F-03). Yalnızca test amaçlı; parola `changeit` |
| `expected/labels.yaml` | Beklenen sonuçlar (otomatik üretilir) |
| `tools/gen_labels.py` | Etiket üretici: beklenen öncelikleri dondurulmuş karar tablosundan hesaplar |
| `tools/check_markers.py` | Kod ile etiketlerin tutarlılık denetimi |
| `tools/evaluate.py` | Bir veya birden fazla CBOM'u etiketlerle karşılaştırır (recall, precision) |
| `tools/test_evaluate.py` | Eşleştirme kurallarının birim testi |
| `results/` | Çalıştırma sonuçlarının arşivi |

## Vaka işaretleme ve eşleştirme kuralı
- Her vaka kendi metodunda (veya konfigürasyon bloğunda) yer alır ve `CASE <id>` yorumuyla işaretlenir.
  İşaretçi, kriptografinin belirlendiği satırdadır.
- **Eşleştirme (`tools/evaluate.py`):**
  - Java: bulgu, işaretçiyi içeren metodun (Javadoc dahil) satır aralığındaysa.
  - YAML: işaretli satır + ondan daha fazla girintili alt satırlar. Properties: tam satır işaret yorumundan ilk boş satıra kadar.
  - Bir vakanın birden fazla işaretçisi olabilir (ör. SSL bundle tanımı ve kullanıldığı satır); bölgeler birleştirilir.
  - İç içe bölgelerde bulgu en özel (en küçük) bölgeye atanır.
  - Kriptografik dosyalar (F-*): dosya yolu etiketteki dizinin altındaysa. Bağımlılıklar (P-*): CBOM'daki kütüphane bileşenleri.
  - Negatif vakanın bölgesine düşen bulgu yanlış pozitiftir; hiçbir vakaya düşmeyen bulgular da precision hesabına katılır.

## Beklenen etiketler
- **Öncelik:** Karar tablosu v1 (dondurulmuş, 3 Aralık 2026) kurallarıyla `tools/gen_labels.py` tarafından hesaplanır.
- **Öneri sınıfı (R1–R7):** Geçicidir; bilgi tabanı dondurulduğunda (1 Mart 2027) bir kez gözden geçirilecek ve değişiklikler kaydedilecektir.
- Bağımlılık vakaları önceliklendirilmez; yalnızca tespit başarımında sayılır.

## Çalıştırma
GitHub Actions iş akışı (`.github/workflows/bench.yml`) projeyi derler, CBOMkit-action ve CBOMkit-theia'yı
sabitlenmiş commit'lerle çalıştırır, pqplan'ı (github.com/atakan-akgul/pqplan) kurup çalıştırır ve üç koşulu
(yalnızca CBOMkit / yalnızca pqplan / birlikte) `tools/evaluate.py` ile değerlendirir. Sonuçlar
`pqc-bench-sonuclari` artifact'i olarak yüklenir; tez için kullanılanlar `results/` altına arşivlenir.

## Durum
- v0.1 (3 Aralık 2026): API, kütüphane, bağımlılık ve kod düzeyindeki negatif vakalar (34/53).
- v0.2 (3 Aralık 2026): konfigürasyon (12), kriptografik dosya (3) ve konfigürasyondaki negatif vakalar (3) eklendi (52/53).
  Yazılmayan tek vaka: C-JDK-01 (isteğe bağlı; JDK 27+ gerektirir).
