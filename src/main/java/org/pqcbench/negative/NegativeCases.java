package org.pqcbench.negative;

import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** Negatif vakalar: bu metotlarda kriptografi YOKTUR. Herhangi bir bulgu yanlış pozitiftir. */
@Component
public class NegativeCases {

    private static final Logger log = LoggerFactory.getLogger(NegativeCases.class);

    /** CASE N-03: Log mesajında algoritma adı geçiyor; kriptografi kullanımı yok. */
    public void announceRotation() {
        log.info("RSA ve ECDSA anahtar rotasyonu planlandı; ayrıntılar için güvenlik ekibine başvurun."); // CASE N-03
    }

    /** CASE N-04: Base64 kodlama ve UUID üretimi; kriptografik koruma değil. */
    public String correlationId(String payload) {
        String encoded = Base64.getEncoder().encodeToString(payload.getBytes(StandardCharsets.UTF_8)); // CASE N-04
        return UUID.randomUUID() + ":" + encoded;
    }

    /**
     * CASE N-07: Aşağıdaki örnek yalnızca belgelemedir ve çalıştırılmaz:
     *
     * <pre>
     * String token = Jwts.builder().subject("x").signWith(privateKey, Jwts.SIG.RS256).compact();
     * Cipher c = Cipher.getInstance("RSA/ECB/PKCS1Padding");
     * </pre>
     */
    public String documentedExampleOnly() {
        return "bkz. Javadoc"; // CASE N-07
    }
}
