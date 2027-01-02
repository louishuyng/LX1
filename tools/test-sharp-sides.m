// The boxes of a row, a card, a key cap and a scroll bar on displays of one and of two pixels a point.
#include "../app/SharpSides.h"
#include <assert.h>
#include <stdbool.h>

static bool whole(float v) { return fabsf(v - roundf(v)) < 0.001f; }

int main(void) {
    LX1Box pane = { 0, 0, 720, 560 }, edges = { 4, 4, 4, 4 };
    assert(LX1PanelRadius(pane, edges, 1, 720, 560) == 4);
    assert(LX1PanelRadius(pane, edges, 0.96f, 720, 560) == 0);
    assert(LX1PanelRadius(pane, edges, 1, 720, 56) == 0);
    pane[3] = 56;
    assert(LX1PanelRadius(pane, edges, 1, 720, 56) == 4);
    edges[3] = 0;
    assert(LX1PanelRadius(pane, edges, 1, 720, 56) == 0);
    LX1Box strip = { 0, 0, 320, 44 }, ends = { 22, 22, 22, 22 };
    assert(LX1PanelRadius(strip, ends, 1, 320, 44) == 22);
    strip[0] = 1;
    assert(LX1PanelRadius(strip, ends, 1, 320, 44) == 0);

    const LX1Box boxes[] = {
        { 16.0f, 88.0f, 295.0f, 38.769234f }, { 88.61536f, 177.15384f, 495.38464f, 213.84616f },
        { 92.8f, 76.5f, 24.0f, 24.0f }, { 578.0f, 64.0f, 4.0f, 329.13022f }, { -0.3f, -16.140198f, 560.0f, 44.0f },
    };
    for (float scale = 1.0f; scale <= 2.0f; scale += 1.0f) {
        for (unsigned i = 0; i < sizeof boxes / sizeof *boxes; ++i) {
            LX1Box was = boxes[i], box = LX1Sharp(was, scale);
            assert(whole(box[0] * scale) && whole(box[1] * scale));
            assert(whole((box[0] + box[2]) * scale) && whole((box[1] + box[3]) * scale));
            for (int k = 0; k < 2; ++k) {
                assert(fabsf(box[k] - was[k]) * scale <= 0.505f);
                assert(fabsf(box[k] + box[k + 2] - was[k] - was[k + 2]) * scale <= 0.505f);
            }
            LX1Box again = LX1Sharp(box, scale);
            for (int k = 0; k < 4; ++k) assert(fabsf(again[k] - box[k]) < 0.001f);
        }
        // The face of a key lies one point inside its rim, on all four sides, wherever the key stands.
        for (float at = 0.0f; at < 2.0f; at += 0.05f) {
            LX1Box rim = LX1Sharp((LX1Box){ at, at, 24.0f, 24.0f }, scale);
            LX1Box face = LX1Sharp((LX1Box){ at + 1.0f, at + 1.0f, 22.0f, 22.0f }, scale);
            assert(fabsf(face[0] - rim[0] - 1.0f) < 0.001f);
            assert(fabsf(rim[0] + rim[2] - face[0] - face[2] - 1.0f) < 0.001f);
            assert(fabsf(rim[2] - 24.0f) < 0.001f && fabsf(face[3] - 22.0f) < 0.001f);
        }
        // Tiles that touch leave no gap.
        LX1Box left = LX1Sharp((LX1Box){ 0.0f, 0.0f, 181.33333f, 20.0f }, scale);
        LX1Box right = LX1Sharp((LX1Box){ 181.33333f, 0.0f, 181.33333f, 20.0f }, scale);
        assert(fabsf(left[0] + left[2] - right[0]) < 0.001f);
        // A caret keeps its width, and a clip without area still hides all of it.
        assert(LX1Sharp((LX1Box){ 10.3f, 0.0f, 1.5f, 20.0f }, scale)[2] == 1.5f);
        assert(LX1Sharp((LX1Box){ 10.3f, 7.7f, 0.0f, 20.0f }, scale)[1] == 7.7f);
    }
    return 0;
}
