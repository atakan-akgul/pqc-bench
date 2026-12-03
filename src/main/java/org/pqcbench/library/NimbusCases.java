package org.pqcbench.library;

import com.nimbusds.jose.EncryptionMethod;
import com.nimbusds.jose.JWEAlgorithm;
import com.nimbusds.jose.JWEHeader;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.ECDHEncrypter;
import com.nimbusds.jose.crypto.ECDSASigner;
import com.nimbusds.jose.crypto.MACSigner;
import com.nimbusds.jose.crypto.RSAEncrypter;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jose.jwk.Curve;
import com.nimbusds.jose.jwk.ECKey;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jose.jwk.gen.ECKeyGenerator;
import com.nimbusds.jose.jwk.gen.RSAKeyGenerator;
import com.nimbusds.jwt.EncryptedJWT;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import java.security.SecureRandom;
import org.springframework.stereotype.Component;

/** nimbus-jose-jwt kullanımları (Spring Security üzerinden geçişli bağımlılık). */
@Component
public class NimbusCases {

    /** CASE L-NIM-01: Erişim token'ı, RS256. */
    public String accessTokenRs256() throws Exception {
        RSAKey rsaJwk = new RSAKeyGenerator(2048).keyID("rsa-1").generate();
        SignedJWT jwt = new SignedJWT(
                new JWSHeader.Builder(JWSAlgorithm.RS256).keyID(rsaJwk.getKeyID()).build(),
                new JWTClaimsSet.Builder().subject("customer-11").build());
        jwt.sign(new RSASSASigner(rsaJwk)); // CASE L-NIM-01
        return jwt.serialize();
    }

    /** CASE L-NIM-02: Uzun süre saklanan imzalı onay (consent) kaydı, ES256. */
    public String consentRecordEs256() throws Exception {
        ECKey ecJwk = new ECKeyGenerator(Curve.P_256).keyID("ec-1").generate();
        SignedJWT jwt = new SignedJWT(
                new JWSHeader.Builder(JWSAlgorithm.ES256).keyID(ecJwk.getKeyID()).build(),
                new JWTClaimsSet.Builder().subject("customer-12").claim("consent", "marketing").build());
        jwt.sign(new ECDSASigner(ecJwk)); // CASE L-NIM-02
        return jwt.serialize();
    }

    /** CASE L-NIM-03: İç servise JWE, RSA-OAEP-256 + A256GCM. */
    public String internalJweRsaOaep() throws Exception {
        RSAKey recipient = new RSAKeyGenerator(2048).generate();
        EncryptedJWT jwt = new EncryptedJWT(
                new JWEHeader(JWEAlgorithm.RSA_OAEP_256, EncryptionMethod.A256GCM),
                new JWTClaimsSet.Builder().subject("svc-ledger").build());
        jwt.encrypt(new RSAEncrypter(recipient.toRSAPublicKey())); // CASE L-NIM-03
        return jwt.serialize();
    }

    /** CASE L-NIM-04: Mobil istemciye kişisel veri, JWE ECDH-ES + A256GCM. */
    public String mobileJweEcdhEs() throws Exception {
        ECKey recipient = new ECKeyGenerator(Curve.P_256).generate();
        EncryptedJWT jwt = new EncryptedJWT(
                new JWEHeader(JWEAlgorithm.ECDH_ES, EncryptionMethod.A256GCM),
                new JWTClaimsSet.Builder().subject("customer-14").claim("phone", "+90 500 000 00 00").build());
        jwt.encrypt(new ECDHEncrypter(recipient.toECPublicKey())); // CASE L-NIM-04
        return jwt.serialize();
    }

    /** CASE L-NIM-05 (isteğe bağlı): HS256 (MACSigner). */
    public String internalTokenHs256() throws Exception {
        byte[] secret = new byte[32];
        new SecureRandom().nextBytes(secret);
        SignedJWT jwt = new SignedJWT(new JWSHeader(JWSAlgorithm.HS256),
                new JWTClaimsSet.Builder().subject("svc-notify").build());
        jwt.sign(new MACSigner(secret)); // CASE L-NIM-05
        return jwt.serialize();
    }
}
