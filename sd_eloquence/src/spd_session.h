/*
 * SPDX-License-Identifier: GPL-2.0-or-later
 *
 * Settings collected by the command reader and copied into each speech job.
 * INT_MIN for rate, pitch or volume selects the voice preset default.
 *
 * Copyright (C) 2026 Mudb0y / Stas Przecinek
 */
#ifndef SD_ELOQUENCE_SPD_SESSION_H
#define SD_ELOQUENCE_SPD_SESSION_H

typedef struct {
    int dialect;
    int voice_slot;
    int rate;
    int pitch;
    int volume;
    int text_mode;
} SpdSettings;

#endif
