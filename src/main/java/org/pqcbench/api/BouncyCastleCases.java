package org.pqcbench.api;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import org.bouncycastle.crypto.AsymmetricCipherKeyPair;
import org.bouncycastle.crypto.engines.AESEngine;
import org.bouncycastle.crypto.generators.RSAKeyPairGenerator;
import org.bouncycastle.crypto.modes.GCMBlockCipher;
import org.bouncycastle.crypto.modes.GCMModeCipher;
import org.bouncycastle.crypto.params.AEADParameters;
import org.bouncycastle.crypto.params.KeyParameter;
import org.bouncycastle.crypto.params.RSAKeyGenerationParameters;
import org.springframework.stereotype.Component;

/** BouncyCastle lightweight API kullanımları (kontrol grubu). */
@Component
public class BouncyCastleCases {

    /** CASE A-BC-01: Arşiv imzalama anahtarı, BC lightweight RSA-2048 anahtar üretimi. */
    public AsymmetricCipherKeyPair archiveSigningKey() {
        RSAKeyPairGenerator gen = new RSAKeyPairGenerator(); // CASE A-BC-01
        gen.init(new RSAKeyGenerationParameters(BigInteger.valueOf(65537), new SecureRandom(), 2048, 112));
        return gen.generateKeyPair();
    }

    /** CASE A-BC-02 (isteğe bağlı): BC lightweight AES-GCM. */
    public byte[] encrypt(byte[] key, byte[] nonce, String text) throws Exception {
        GCMModeCipher gcm = GCMBlockCipher.newInstance(AESEngine.newInstance()); // CASE A-BC-02
        gcm.init(true, new AEADParameters(new KeyParameter(key), 128, nonce));
        byte[] in = text.getBytes(StandardCharsets.UTF_8);
        byte[] out = new byte[gcm.getOutputSize(in.length)];
        int len = gcm.processBytes(in, 0, in.length, out, 0);
        gcm.doFinal(out, len);
        return out;
    }
}
