package org.pqcbench;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Hayalî "ödeme bildirim hizmeti". Bu uygulama çalıştırılmak için değil, kriptografi envanteri
 * araçlarıyla taranmak için yazılmıştır. Her vaka kendi metodundadır ve {@code CASE <id>} yorumuyla
 * işaretlenmiştir; beklenen sonuçlar {@code expected/labels.yaml} dosyasındadır.
 */
@SpringBootApplication
public class PqcBenchApplication {
    public static void main(String[] args) {
        SpringApplication.run(PqcBenchApplication.class, args);
    }
}
