package org.pqcbench.library;

import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jose.jwk.gen.RSAKeyGenerator;
import com.nimbusds.jose.jwk.source.ImmutableJWKSet;
import com.nimbusds.jose.proc.SecurityContext;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.oauth2.jose.jws.SignatureAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;
import org.springframework.stereotype.Component;

/**
 * Spring Security kullanımları. Bean olarak tanımlanmadı (uygulamanın başlatılması gerekmiyor);
 * yalnızca tarama için.
 */
@Component
public class SpringSecurityCases {

    /** CASE L-SEC-01: RS256 imzalı JWT doğrulama, açık anahtarla. */
    public JwtDecoder decoderWithPublicKey() throws Exception {
        RSAKey key = new RSAKeyGenerator(2048).generate();
        return NimbusJwtDecoder.withPublicKey(key.toRSAPublicKey())
                .signatureAlgorithm(SignatureAlgorithm.RS256) // CASE L-SEC-01
                .build();
    }

    /** CASE L-SEC-02: JWK Set adresinden ES256 imzalı JWT doğrulama. */
    public JwtDecoder decoderWithJwkSetUri() {
        return NimbusJwtDecoder.withJwkSetUri("https://auth.example.org/.well-known/jwks.json")
                .jwsAlgorithm(SignatureAlgorithm.ES256) // CASE L-SEC-02
                .build();
    }

    /** CASE L-SEC-03: NimbusJwtEncoder ile RS256 token üretimi (RSA JWK). */
    public String encodeToken() throws Exception {
        RSAKey rsaKey = new RSAKeyGenerator(2048).keyID("issuer-1").generate();
        JwtEncoder encoder = new NimbusJwtEncoder(new ImmutableJWKSet<SecurityContext>(new JWKSet(rsaKey)));
        JwsHeader header = JwsHeader.with(SignatureAlgorithm.RS256).build(); // CASE L-SEC-03
        JwtClaimsSet claims = JwtClaimsSet.builder().subject("customer-23").build();
        return encoder.encode(JwtEncoderParameters.from(header, claims)).getTokenValue();
    }

    /** CASE L-SEC-04: BCrypt parola özeti. */
    public String hashPassword(String raw) {
        BCryptPasswordEncoder encoder = new BCryptPasswordEncoder(12); // CASE L-SEC-04
        return encoder.encode(raw);
    }
}
