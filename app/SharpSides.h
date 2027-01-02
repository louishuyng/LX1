// A side between two device pixels is drawn as a grey line. Blood puts letters and icons on whole pixels by itself,
// and here the boxes, the pictures and what cuts them off go there too, on every kind of display.
#pragma once
#include <math.h>
#include <stdint.h>

typedef float LX1Box __attribute__((ext_vector_type(4)));

// A caret, a dot or a thin line keeps its width, or it would be one pixel wide here and two there.
static const float LX1Thin = 4.0f;

// Only the opaque ground of a whole panel can give its four corners to Core Animation.
static inline float LX1PanelRadius(LX1Box box, LX1Box edges, float opacity, float w, float h) {
    if (opacity != 1 || box[0] != 0 || box[1] != 0 || box[2] != w || box[3] != h) return 0;
    float r = edges[0];
    return r > 0 && edges[1] == r && edges[2] == r && edges[3] == r ? r : 0;
}

// Half a pixel goes up. Sums of points end a hair beside the half, and must not make a side go the other way.
static inline float LX1Pixel(float v) { return floorf(v + 0.5f + 1.0f / 256.0f); }

static inline void LX1SharpAxis(float *at, float *size, float scale) {
    float from = LX1Pixel(*at * scale);
    if (*size >= LX1Thin) *size = (LX1Pixel((*at + *size) * scale) - from) / scale;
    *at = from / scale;
}

// x, y, width and height in points. Both sides go to their nearest pixel, so boxes that touch still touch.
static inline LX1Box LX1Sharp(LX1Box box, float scale) {
    if (!(scale > 0.0f) || !(box[2] > 0.0f) || !(box[3] > 0.0f)) return box;
    float x = box[0], y = box[1], w = box[2], h = box[3];
    LX1SharpAxis(&x, &w, scale);
    LX1SharpAxis(&y, &h, scale);
    return (LX1Box){ x, y, w, h };
}
