#!/usr/bin/env python3
"""expected/labels.yaml dosyasını üretir.

Beklenen öncelikler, dondurulmuş karar tablosu v1 (3 Aralık 2026) kurallarıyla HESAPLANIR;
elle yazılmaz. Kaynak: karar-tablosu-v1.md (proje dokümanı).
"""
import pathlib

def priority(t, life, exp, defn):
    if t == "PQC":
        return "Düşük", "K6"
    if t == "SYM":
        return "Düşük", "K1"
    if t == "SYMW":
        return "Orta", "K7"
    s = {"KE": 2, "SIG": 1}[t] + (life == "uzun") + (t == "KE" and exp == "dış") + (defn == "kod")
    p = "Kritik" if s >= 4 else "Yüksek" if s == 3 else "Orta" if s == 2 else "Düşük"
    if p == "Düşük":
        return "Orta", f"puan {s} -> K5"
    return p, f"puan {s}"

J = "src/main/java/org/pqcbench/"
R = "src/main/resources/"
# id, kategori, bileşen, dosya, tip, algoritma, ömür, maruziyet, tanım, öneri, çekirdek?, yazıldı?, senaryo
CASES = [
 ("A-JCA-01","api","JDK",J+"api/JcaCases.java","SIG","SHA256withRSA / RSA-2048","uzun","-","kod","R3",1,1,"Uzun süre doğrulanabilir kalması gereken dekont imzası"),
 ("A-JCA-02","api","JDK",J+"api/JcaCases.java","SYM","AES-256-GCM","-","-","kod","R7",1,1,"Kayıt şifreleme"),
 ("A-JCA-03","api","JDK",J+"api/JcaCases.java","KE","ECDH P-256","uzun","iç","kod","R2",1,1,"İç arşiv servisine giden uzun saklanan verinin anahtarı"),
 ("A-JCA-04","api","JDK",J+"api/JcaCases.java","KE","RSA-OAEP-256","uzun","dış","kod","R2",1,1,"İş ortağına kişisel veri için anahtar taşıma"),
 ("A-JCA-05","api","JDK",J+"api/JcaCases.java","SIG","Ed25519","kısa","-","kod","R3",0,1,"Webhook istek imzası"),
 ("A-JCA-06","api","JDK",J+"api/JcaCases.java","KE","TLSv1.3","kısa","dış","kod","R1",1,1,"Dış API'ye TLS istemci bağlantısı"),
 ("A-JCA-07","api","JDK",J+"api/JcaCases.java","PQC","ML-KEM-768","-","-","kod","R7",1,1,"PQC anahtar kapsülleme"),
 ("A-JCA-08","api","JDK",J+"api/JcaCases.java","SYMW","SHA-1","-","-","kod","R6",0,1,"Dosya bütünlük kontrolü"),
 ("A-BC-01","api","BouncyCastle",J+"api/BouncyCastleCases.java","SIG","RSA-2048 keygen","uzun","-","kod","R3",1,1,"Arşiv imzalama anahtarı"),
 ("A-BC-02","api","BouncyCastle",J+"api/BouncyCastleCases.java","SYM","AES-GCM","-","-","kod","R7",0,1,"Şifreleme"),
 ("L-JJWT-01","library","jjwt",J+"library/JjwtCases.java","SIG","RS256","kısa","-","kod","R4",1,1,"Erişim token'ı"),
 ("L-JJWT-02","library","jjwt",J+"library/JjwtCases.java","SIG","ES256","kısa","-","kod","R4",1,1,"Erişim token'ı"),
 ("L-JJWT-03","library","jjwt",J+"library/JjwtCases.java","SYM","HS256","-","-","kod","R7",1,1,"İç token"),
 ("L-JJWT-04","library","jjwt",J+"library/JjwtCases.java","SIG","PS256","kısa","-","kod","R4",0,1,"Yenileme token'ı"),
 ("L-JJWT-05","library","jjwt",J+"library/JjwtCases.java","KE","RSA-OAEP-256 + A256GCM","uzun","dış","kod","R4",1,1,"Kişisel veri taşıyan JWE"),
 ("L-NIM-01","library","nimbus-jose-jwt",J+"library/NimbusCases.java","SIG","RS256","kısa","-","kod","R4",1,1,"Erişim token'ı"),
 ("L-NIM-02","library","nimbus-jose-jwt",J+"library/NimbusCases.java","SIG","ES256","uzun","-","kod","R4",1,1,"Uzun saklanan imzalı onay kaydı"),
 ("L-NIM-03","library","nimbus-jose-jwt",J+"library/NimbusCases.java","KE","RSA-OAEP-256 + A256GCM","kısa","iç","kod","R4",1,1,"İç servise JWE"),
 ("L-NIM-04","library","nimbus-jose-jwt",J+"library/NimbusCases.java","KE","ECDH-ES + A256GCM","uzun","dış","kod","R4",1,1,"Mobil istemciye kişisel veri"),
 ("L-NIM-05","library","nimbus-jose-jwt",J+"library/NimbusCases.java","SYM","HS256","-","-","kod","R7",0,1,"İç token"),
 ("L-SEC-01","library","Spring Security",J+"library/SpringSecurityCases.java","SIG","RS256","kısa","-","kod","R4",1,1,"JWT doğrulama (açık anahtar)"),
 ("L-SEC-02","library","Spring Security",J+"library/SpringSecurityCases.java","SIG","ES256","kısa","-","kod","R4",1,1,"JWT doğrulama (JWK Set)"),
 ("L-SEC-03","library","Spring Security",J+"library/SpringSecurityCases.java","SIG","RS256","kısa","-","kod","R4",1,1,"Token üretimi"),
 ("L-SEC-04","library","Spring Security",J+"library/SpringSecurityCases.java","SYM","BCrypt","-","-","kod","R7",1,1,"Parola özeti"),
 ("C-TLS-01","config","Spring Boot",R+"application.yml","KE","TLS (server.ssl)","kısa","dış","konfig.","R1",1,1,"Dışa açık REST API"),
 ("C-TLS-02","config","Spring Boot",R+"application-legacy.properties","KE","TLS (server.ssl)","kısa","dış","konfig.","R1",1,1,"Aynısı, properties biçimi"),
 ("C-TLS-03","config","Spring Boot",R+"application-partner.yml","KE","mTLS","uzun","dış","konfig.","R1",0,1,"İş ortağıyla mTLS"),
 ("C-TLS-04","config","Spring Boot",R+"application-bundle.yml","KE","TLS (SSL bundle, PEM EC)","kısa","dış","konfig.","R1",1,1,"SSL bundle"),
 ("C-TLS-05","config","Spring Boot",R+"application-prod.yml","KE","TLS (profil + ${ENV})","uzun","dış","konfig.","R1",1,1,"Üretim profili"),
 ("C-OA-01","config","Spring Security",R+"application.yml","SIG","jws-algorithms RS256,ES256","kısa","-","konfig.","R4",1,1,"Resource server"),
 ("C-OA-02","config","Spring Security",R+"application-idp.yml","SIG","örtük RS256 (yalnızca jwk-set-uri)","kısa","-","konfig.","R4",1,1,"Resource server"),
 ("C-OA-03","config","Spring Security",R+"application-offline.yml","SIG","public-key-location (RSA)","kısa","-","konfig.","R4",1,1,"Resource server"),
 ("C-KAF-01","config","Kafka",R+"application.yml","KE","Kafka SSL + mTLS","uzun","iç","konfig.","R1",1,1,"İşlem kayıtları akışı"),
 ("C-KAF-02","config","Kafka",R+"application-notify.yml","KE","Kafka SASL_SSL + SCRAM-SHA-512","kısa","iç","konfig.","R1",1,1,"Bildirim olayları"),
 ("C-KAF-03","config","Kafka",R+"application.yml","KE","ssl.enabled.protocols / ssl.cipher.suites","uzun","iç","konfig.","R1",0,1,"Kafka TLS ayarları"),
 ("C-KAF-04","config","Kafka",R+"application-bundle.yml","KE","spring.kafka.ssl.bundle","kısa","iç","konfig.","R1",0,1,"Kafka SSL bundle"),
 ("C-JDK-01","config","JDK","(ayrı modül, JDK 27+)","PQC","X25519MLKEM768","-","-","konfig.","R7",0,0,"Hibrit TLS grubu"),
 ("F-01","artifact","PKI",R+"tls/ca/","SIG","RSA-4096 kök CA sertifikası ve güven deposu","uzun","-","konfig.","R4",1,1,"Güven deposundaki kök CA"),
 ("F-02","artifact","PKI",R+"tls/ec/","SIG","EC P-256 özel anahtar ve sertifika (PEM)","kısa","-","konfig.","R4",1,1,"TLS özel anahtarı"),
 ("F-03","artifact","PKI",R+"tls/p12/","SIG","PKCS12 anahtar depoları (RSA-2048)","kısa","-","konfig.","R4",0,1,"Anahtar deposu"),
]
DEPS = [  # id, bileşen, çekirdek?, yazıldı?, not
 ("P-01","jjwt",1,1,"doğrudan bağımlılık (jjwt-api/impl/jackson 0.13.0)"),
 ("P-02","nimbus-jose-jwt",1,1,"spring-boot-starter-security-oauth2-resource-server üzerinden geçişli"),
 ("P-03","BouncyCastle",1,1,"bcprov-jdk18on 1.85, doğrudan"),
 ("P-04","kafka-clients",1,1,"spring-boot-starter-kafka üzerinden geçişli"),
 ("P-05","Spring Boot",0,1,"spring-boot-starter-parent 4.2.0"),
]
NEG = [  # id, dosya, yazıldı?, sınadığı şey
 ("N-01",R+"application-dev.yml",1,"server.ssl.enabled: false"),
 ("N-02",R+"application.yml",1,"yorum satırına alınmış jws-algorithms"),
 ("N-03",J+"negative/NegativeCases.java",1,"log mesajında algoritma adı"),
 ("N-04",J+"negative/NegativeCases.java",1,"Base64/UUID"),
 ("N-05","pom.xml",1,"yalnızca test kapsamındaki bcpkix-jdk18on"),
 ("N-06","src/test/java/org/pqcbench/negative/TestOnlyJwtHelper.java",1,"test kodundaki JWT"),
 ("N-07",J+"negative/NegativeCases.java",1,"Javadoc'taki örnek kod"),
 ("N-08",R+"application.yml",1,"başka bir kütüphanenin 'algorithm' ayarı"),
]

def q(s):
    return '"' + str(s).replace('"', '\\"') + '"'

out = ["# OTOMATİK ÜRETİLDİ: tools/gen_labels.py — elle düzenlemeyin.",
       "# Beklenen öncelikler: karar tablosu v1 (dondurulmuş, 2026-12-03).",
       "# Beklenen öneri sınıfları geçicidir; bilgi tabanı dondurulunca (2027-03-01) gözden geçirilecek.",
       "schema_version: 1", "decision_table: v1", "cases:"]
for (cid, cat, comp, f, t, alg, life, exp, defn, act, core, done, scen) in CASES:
    p, rule = priority(t, life, exp, defn)
    out += [f"  - id: {cid}", f"    positive: true", f"    category: {cat}", f"    component: {q(comp)}",
            f"    file: {q(f)}"] + ([] if cat == "artifact" else [f"    marker: {q('CASE ' + cid)}"]) + [f"    usage_type: {t if t != 'SYMW' else 'SYM'}",
            f"    algorithm: {q(alg)}", f"    data_lifetime: {q(life)}", f"    exposure: {q(exp)}",
            f"    definition: {q(defn)}", f"    scenario: {q(scen)}", f"    expected_priority: {q(p)}",
            f"    priority_rule: {q(rule)}", f"    expected_action: {act}", f"    core: {str(bool(core)).lower()}",
            f"    implemented: {str(bool(done)).lower()}"]
for (cid, comp, core, done, note) in DEPS:
    out += [f"  - id: {cid}", f"    positive: true", f"    category: dependency", f"    component: {q(comp)}",
            f"    file: \"pom.xml\"", f"    note: {q(note)}", f"    expected_priority: null",
            f"    expected_action: null", f"    core: {str(bool(core)).lower()}", f"    implemented: {str(bool(done)).lower()}"]
for (cid, f, done, what) in NEG:
    out += [f"  - id: {cid}", f"    positive: false", f"    file: {q(f)}", f"    marker: {q('CASE ' + cid)}",
            f"    tests: {q(what)}", f"    implemented: {str(bool(done)).lower()}"]

root = pathlib.Path(__file__).resolve().parent.parent
(root / "expected" / "labels.yaml").write_text("\n".join(out) + "\n", encoding="utf-8")
print("yazıldı:", len(CASES) + len(DEPS), "pozitif,", len(NEG), "negatif")
