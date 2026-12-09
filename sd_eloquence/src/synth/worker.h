/*
 * SPDX-License-Identifier: GPL-2.0-or-later
 *
 * synth/worker.h -- synchronous ECI synthesis with a queue for requests
 * received while libspeechd_module is sending audio.
 *
 * Copyright (C) 2026 Mudb0y / Stas Przecinek
 */
#ifndef SD_ELOQUENCE_SYNTH_WORKER_H
#define SD_ELOQUENCE_SYNTH_WORKER_H

#include "job.h"
#include "../eci/engine.h"
#include "../audio/sink.h"
#include "../config.h"

typedef struct SynthWorker SynthWorker;

/* The caller retains ownership of the engine and sink. */
SynthWorker *worker_create(EciEngine *engine, AudioSink *sink, const EloqConfig *cfg);

/* Submit a job. The worker takes ownership; it frees via synth_job_free
 * after execution. */
void worker_submit(SynthWorker *w, synth_job *job);

int worker_busy(const SynthWorker *w);
void worker_request_stop(SynthWorker *w);
void worker_pause(SynthWorker *w);

void worker_destroy(SynthWorker *w);

#endif
