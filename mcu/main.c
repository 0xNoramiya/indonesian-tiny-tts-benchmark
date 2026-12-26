/* SPDX-License-Identifier: GPL-3.0-only
 *
 * Follows piperlite_e2e_main.c of sanoTTS, without its comparison against 32-bit weights, which ArboTTS does not publish.
 *   main <bundle folder> <write|time> ids.bin...
 */
#define _POSIX_C_SOURCE 199309L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "snt_front_q8.h"
#include "snt_piperlite_q8.h"

#define RATE 22050.0

static void *allocate(size_t bytes) {
    void *p = malloc(bytes);
    if (!p) { fprintf(stderr, "out of memory\n"); exit(1); }
    return p;
}

static void *load(const char *folder, const char *name, size_t *bytes) {
    char path[1024];
    snprintf(path, sizeof path, "%s%s", folder, name);
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "missing %s\n", path); exit(1); }
    fseek(f, 0, SEEK_END);
    *bytes = (size_t)ftell(f);
    rewind(f);
    void *data = allocate(*bytes);
    if (fread(data, 1, *bytes, f) != *bytes) { fprintf(stderr, "cannot read %s\n", path); exit(1); }
    fclose(f);
    return data;
}

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

/* Number of samples, or 0 when the model refuses the ids. The caller frees *audio. */
static long speak(const snt_front_q8_model *front, const snt_piperlite_q8_model *voice, const int32_t *ids, int tokens, float **audio) {
    int32_t *durations = allocate(tokens * sizeof *durations);
    size_t bytes = snt_front_q8_duration_arena_bytes(front, tokens);
    void *arena = allocate(bytes);
    long frames = snt_front_q8_durations(front, ids, tokens, 1.0f, durations, arena, bytes);
    free(arena);
    if (frames <= 0) { free(durations); return 0; }

    float *latent = allocate((size_t)front->a_out * frames * sizeof *latent);
    bytes = snt_front_q8_latent_arena_bytes(front, tokens, frames);
    arena = allocate(bytes);
    int failed = snt_front_q8_latent(front, ids, durations, tokens, frames, latent, arena, bytes);
    free(arena);
    free(durations);
    if (failed) { free(latent); return 0; }

    *audio = allocate((size_t)frames * SNT_PIPERLITE_Q8_HOP * sizeof **audio);
    bytes = snt_piperlite_q8_arena_bytes(voice, (int)frames);
    arena = allocate(bytes);
    failed = snt_piperlite_q8_synthesize(voice, latent, (int)frames, *audio, arena, bytes);
    free(arena);
    free(latent);
    if (failed) { free(*audio); return 0; }
    return frames * SNT_PIPERLITE_Q8_HOP;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: main <bundle folder> <write|time> ids.bin...\n"); return 2; }
    size_t a, b, c, d;
    void *front_meta = load(argv[1], "/front_meta.bin", &a), *front_weights = load(argv[1], "/front_weights.bin", &b);
    void *voice_meta = load(argv[1], "/voice_meta.bin", &c), *voice_weights = load(argv[1], "/voice_weights.bin", &d);
    snt_front_q8_model front;
    snt_piperlite_q8_model voice;
    if (snt_front_q8_init(&front, front_meta, a, front_weights, b) || snt_piperlite_q8_init(&voice, voice_meta, c, voice_weights, d)) {
        fprintf(stderr, "the bundle does not fit this version of sanoTTS\n");
        return 1;
    }
    double seconds = 0, spoken = 0;
    int refused = 0;
    for (int i = 3; i < argc; i++) {
        size_t bytes;
        int32_t *ids = load(argv[i], "", &bytes);
        float *audio;
        double start = now();
        long samples = speak(&front, &voice, ids, (int)(bytes / sizeof *ids), &audio);
        seconds += now() - start;
        spoken += samples / RATE;
        free(ids);
        if (!samples) { fprintf(stderr, "refused %s\n", argv[i]); refused++; continue; }
        if (!strcmp(argv[2], "write")) {
            char path[1100];
            snprintf(path, sizeof path, "%s.f32", argv[i]);
            FILE *f = fopen(path, "wb");
            if (!f || fwrite(audio, sizeof *audio, samples, f) != (size_t)samples || fclose(f)) { fprintf(stderr, "cannot write %s\n", path); return 1; }
        }
        free(audio);
    }
    if (!strcmp(argv[2], "time"))
        printf("{\"system\": \"arbotts-mcu\", \"threads\": 1, \"times_real_time\": %.1f, \"sentences\": %d}\n", spoken / seconds, argc - 3 - refused);
    return refused > 0;
}
