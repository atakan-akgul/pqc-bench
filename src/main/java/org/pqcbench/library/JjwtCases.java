package org.pqcbench.library;

import io.jsonwebtoken.Jwts;
import java.security.KeyPair;
import javax.crypto.SecretKey;
import org.springframework.stereotype.Component;

/** jjwt (0.13.x) kullanımları. Anahtarlar da kütüphane API'siyle üretilir; projede JCA çağrısı yoktur. */
@Component
public class JjwtCases {

    /** CASE L-JJWT-01: Erişim token'ı, RS256. */
    public String accessTokenRs256() {
        KeyPair kp = Jwts.SIG.RS256.keyPair().build();
        return Jwts.builder().subject("customer-1").signWith(kp.getPrivate(), Jwts.SIG.RS256).compact(); // CASE L-JJWT-01
    }

    /** CASE L-JJWT-02: Erişim token'ı, ES256. */
    public String accessTokenEs256() {
        KeyPair kp = Jwts.SIG.ES256.keyPair().build();
        return Jwts.builder().subject("customer-2").signWith(kp.getPrivate(), Jwts.SIG.ES256).compact(); // CASE L-JJWT-02
    }

    /** CASE L-JJWT-03: İç token, HS256 (HMAC-SHA256). */
    public String internalTokenHs256() {
        SecretKey key = Jwts.SIG.HS256.key().build();
        return Jwts.builder().subject("svc-notify").signWith(key, Jwts.SIG.HS256).compact(); // CASE L-JJWT-03
    }

    /** CASE L-JJWT-04 (isteğe bağlı): Yenileme token'ı, PS256 (RSASSA-PSS). */
    public String refreshTokenPs256() {
        KeyPair kp = Jwts.SIG.PS256.keyPair().build();
        return Jwts.builder().subject("customer-4").signWith(kp.getPrivate(), Jwts.SIG.PS256).compact(); // CASE L-JJWT-04
    }

    /** CASE L-JJWT-05: Kişisel veri taşıyan JWE, RSA-OAEP-256 anahtar taşıma + A256GCM içerik şifreleme. */
    public String personalDataJwe() {
        KeyPair recipient = Jwts.SIG.RS256.keyPair().build();
        return Jwts.builder()
                .subject("customer-5")
                .claim("iban", "TR00 0000 0000 0000 0000 0000 00")
                .encryptWith(recipient.getPublic(), Jwts.KEY.RSA_OAEP_256, Jwts.ENC.A256GCM) // CASE L-JJWT-05
                .compact();
    }
}
