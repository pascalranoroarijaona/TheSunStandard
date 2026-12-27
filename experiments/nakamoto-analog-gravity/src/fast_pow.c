#include <stdint.h>
#include <string.h>
#include <openssl/sha.h>

/*
 * Mine un en-tête Bitcoin de 80 octets (SHA-256d) jusqu'à trouver hash <= target_be.
 * Retourne 1 si un nonce valide est trouvé (écrit dans header[76..79] et *out_nonce),
 * et copie le hash big-endian dans out_hash_be[32]. Retourne 0 sinon.
 */
int grind_header(
    uint8_t *header,
    const uint8_t *target_be,
    uint32_t start_nonce,
    uint32_t max_tries,
    uint32_t *out_nonce,
    uint8_t *out_hash_be
) {
    uint8_t h1[32];
    uint8_t h2[32];
    uint8_t h_be[32];

    for (uint32_t i = 0; i < max_tries; i++) {
        uint32_t nonce = start_nonce + i;
        header[76] = (uint8_t)(nonce & 0xFF);
        header[77] = (uint8_t)((nonce >> 8) & 0xFF);
        header[78] = (uint8_t)((nonce >> 16) & 0xFF);
        header[79] = (uint8_t)((nonce >> 24) & 0xFF);

        SHA256(header, 80, h1);
        SHA256(h1, 32, h2);

        for (int k = 0; k < 32; k++) {
            h_be[k] = h2[31 - k];
        }

        if (memcmp(h_be, target_be, 32) <= 0) {
            *out_nonce = nonce;
            memcpy(out_hash_be, h_be, 32);
            return 1;
        }
    }
    return 0;
}