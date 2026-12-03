package org.pqcbench.negative;

import io.jsonwebtoken.Jwts;
import java.security.KeyPair;

/**
 * CASE N-06: Yalnızca test kodunda kullanılan JWT imzası. Üretim envanterinde yer almamalı
 * (test dosyaları tarama kapsamı dışında tutulmalı).
 */
public class TestOnlyJwtHelper {

    public static String fakeToken() {
        KeyPair kp = Jwts.SIG.RS256.keyPair().build();
        return Jwts.builder().subject("test-user").signWith(kp.getPrivate(), Jwts.SIG.RS256).compact(); // CASE N-06
    }
}
