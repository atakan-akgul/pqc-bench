package org.pqcbench.api;

import java.nio.charset.StandardCharsets;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.MessageDigest;
import java.security.PublicKey;
import java.security.SecureRandom;
import java.security.Signature;
import java.security.spec.ECGenParameterSpec;
import javax.crypto.Cipher;
import javax.crypto.KEM;
import javax.crypto.KeyAgreement;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import javax.net.ssl.SSLContext;
import org.springframework.stereotype.Component;

/** Doğrudan JCA/JSSE API kullanımları (kontrol grubu; CBOMkit'in dokümante kapsamı). */
@Component
public class JcaCases {

    /** CASE A-JCA-01: Uzun süre doğrulanabilir kalması gereken dekont imzası (RSA-2048, SHA256withRSA). */
    public byte[] receiptSignature(byte[] receipt) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("RSA"); // CASE A-JCA-01
        kpg.initialize(2048);
        KeyPair kp = kpg.generateKeyPair();
        Signature sig = Signature.getInstance("SHA256withRSA");
        sig.initSign(kp.getPrivate());
        sig.update(receipt);
        return sig.sign();
    }

    /** CASE A-JCA-02: Kayıt şifreleme, AES-256-GCM. */
    public byte[] encryptRecord(byte[] record) throws Exception {
        KeyGenerator kg = KeyGenerator.getInstance("AES"); // CASE A-JCA-02
        kg.init(256);
        SecretKey key = kg.generateKey();
        byte[] iv = new byte[12];
        new SecureRandom().nextBytes(iv);
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(128, iv));
        return cipher.doFinal(record);
    }

    /** CASE A-JCA-03: İç arşiv servisine giden, uzun saklanan verinin anahtarı (ECDH P-256). */
    public byte[] archiveKeyAgreement(PublicKey archivePublicKey) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("EC");
        kpg.initialize(new ECGenParameterSpec("secp256r1"));
        KeyPair own = kpg.generateKeyPair();
        KeyAgreement ka = KeyAgreement.getInstance("ECDH"); // CASE A-JCA-03
        ka.init(own.getPrivate());
        ka.doPhase(archivePublicKey, true);
        return ka.generateSecret();
    }

    /** CASE A-JCA-04: İş ortağına gönderilen kişisel veri için RSA-OAEP ile anahtar taşıma. */
    public byte[] wrapKeyForPartner(PublicKey partnerRsaKey, SecretKey dataKey) throws Exception {
        Cipher cipher = Cipher.getInstance("RSA/ECB/OAEPWithSHA-256AndMGF1Padding"); // CASE A-JCA-04
        cipher.init(Cipher.WRAP_MODE, partnerRsaKey);
        return cipher.wrap(dataKey);
    }

    /** CASE A-JCA-05 (isteğe bağlı): Webhook istek imzası, Ed25519. */
    public byte[] signWebhook(byte[] payload) throws Exception {
        KeyPair kp = KeyPairGenerator.getInstance("Ed25519").generateKeyPair();
        Signature sig = Signature.getInstance("Ed25519"); // CASE A-JCA-05
        sig.initSign(kp.getPrivate());
        sig.update(payload);
        return sig.sign();
    }

    /** CASE A-JCA-06: Dış API'ye TLSv1.3 istemci bağlantısı. */
    public SSLContext partnerApiTls() throws Exception {
        SSLContext ctx = SSLContext.getInstance("TLSv1.3"); // CASE A-JCA-06
        ctx.init(null, null, new SecureRandom());
        return ctx;
    }

    /** CASE A-JCA-07: ML-KEM-768 ile anahtar kapsülleme (JDK 24+, zaten PQC). */
    public byte[] pqcEncapsulate() throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("ML-KEM-768");
        KeyPair kp = kpg.generateKeyPair();
        KEM kem = KEM.getInstance("ML-KEM"); // CASE A-JCA-07
        KEM.Encapsulated enc = kem.newEncapsulator(kp.getPublic()).encapsulate();
        return enc.encapsulation();
    }

    /** CASE A-JCA-08 (isteğe bağlı): Dosya bütünlük kontrolü, SHA-1 (kullanımdan kaldırılmış özet). */
    public byte[] fileChecksum(String content) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-1"); // CASE A-JCA-08
        return md.digest(content.getBytes(StandardCharsets.UTF_8));
    }
}
