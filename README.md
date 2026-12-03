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
| `src/main/resources/` | Konfigürasyon vakaları (sonraki sürümde) |
| `expected/labels.yaml` | Beklenen sonuçlar (otomatik üretilir) |
| `tools/gen_labels.py` | Etiket üretici: beklenen öncelikleri dondurulmuş karar tablosundan hesaplar |
| `tools/check_markers.py` | Kod ile etiketlerin tutarlılık denetimi |

## Vaka işaretleme ve eşleştirme kuralı
- Her vaka kendi metodunda (veya konfigürasyon bloğunda) yer alır ve `CASE <id>` yorumuyla işaretlenir.
  İşaretçi, kriptografinin belirlendiği satırdadır.
- **Eşleştirme:** Bir araç bulgusu, işaretçiyi içeren metodun satır aralığına düşüyorsa o vakayı bulmuş sayılır.
  Negatif bir vakanın aralığına düşen bulgu yanlış pozitiftir.

## Beklenen etiketler
- **Öncelik:** Karar tablosu v1 (dondurulmuş, 3 Aralık 2026) kurallarıyla `tools/gen_labels.py` tarafından hesaplanır.
- **Öneri sınıfı (R1–R7):** Geçicidir; bilgi tabanı dondurulduğunda (1 Mart 2027) bir kez gözden geçirilecek ve değişiklikler kaydedilecektir.
- Bağımlılık vakaları önceliklendirilmez; yalnızca tespit başarımında sayılır.

## Çalıştırma
GitHub Actions iş akışı (`.github/workflows/bench.yml`) projeyi derler, CBOMkit-action ve CBOMkit-theia'yı
sabitlenmiş commit'lerle çalıştırır ve sonuçları `pqc-bench-sonuclari` artifact'i olarak yükler.

## Durum
- v0.1 (Aralık 2026): API, kütüphane, bağımlılık ve kod düzeyindeki negatif vakalar yazıldı (34/53).
- Sonraki: konfigürasyon vakaları, kriptografik dosyalar, konfigürasyon düzeyindeki negatif vakalar.
