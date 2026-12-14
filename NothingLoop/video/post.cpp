#include <bits/stdc++.h>
using namespace std;
const int H = 1080, W = 1920, S = W / 4, T = H / 4;
using B = unsigned char;
static float li[T][S], tmp[T][S], glow[T][S];
float sat(float x) { return clamp(x, 0.f, 1.f); }
float sq(float a) { return a * a; }
float bell(float a) { return expf(-a * a); }
void blur(float in[T][S], float out[T][S], int k) {
  for (int j = 0; j < T; j++) {
    float v = 0;
    for (int x = -k; x <= k; x++)
      v += in[j][max(x, 0)];
    for (int x = 0; x < S; x++) {
      tmp[j][x] = v / (1 + 2 * k);
      v += in[j][min(S - 1, x + k + 1)] - in[j][max(0, x - k)];
    }
  }
  for (int x = 0; x < S; x++) {
    float v = 0;
    for (int j = -k; j <= k; j++)
      v += tmp[max(0, j)][x];
    for (int j = 0; j < T; j++) {
      out[j][x] = v / (1 + 2 * k);
      v += tmp[min(T - 1, j + k + 1)][x] - tmp[max(0, j - k)][x];
    }
  }
}
extern "C" void finish(B *p, int n, float gx, float gy, float intensity) {
  for (int y = 0; y < T; y++) {
    for (int x = 0; x < S; x++) {
      int av = 0;
      for (int j = 0; j < 4; j++)
        for (int i = 0; i < 4; i++) {
          B *q = p + 3 * ((4 * y + j) * W + 4 * x + i);
          av += q[0] + 2 * q[1] + q[2];
        }
      li[y][x] = sq(sat((av * (1.f / 64) - 151.f) / 104.f));
    }
  }
  blur(li, glow, 4);
  blur(glow, glow, 6);
  blur(glow, glow, 9);
  float white = bell((n - 90) / 3.7f) * .074f;
  float veil = bell((n - 179) / 5.0f) * .032f;
  for (int y = 0; y < H; y++) {
    float ty = (y - 1.5f) * .25f;
    int j = clamp(int(ty), 0, T - 2);
    ty = sat(ty - j);
    float v = (y - 540) / 540.f;
    float row[S];
    for (int x = 0; x < S; x++)
      row[x] = glow[j][x] * (1 - ty) + glow[j + 1][x] * ty;
    for (int x = 0; x < W; x++) {
      float tx = (x - 1.5f) * .25f;
      int i = clamp(int(tx), 0, S - 2);
      tx = sat(tx - i);
      float g = (row[i] + tx * (row[i + 1] - row[i])) * .108f;
      float light = 0;
      if (intensity > 1.e-3f) {
        float dx = x - gx, dy = y - gy;
        float d = sq(dx) + sq(dy);
        light = intensity * (.63f * expf(-d * .0021f) + .255f * expf(-d * .00017f) +
                             .12f * expf(-d * .000012f) + .22f * bell(dy / 4.f) * bell(dx / 236.f));
      }
      float u = (x - 960) / 960.f;
      float vig = 1.f - .017f * sq(.65f * u * u + .59f * v * v);
      unsigned h = (y * 1920 + x) * 179426549u + n * 135787u;
      h ^= h >> 15;
      h *= 0x65bd3d3d;
      h ^= h >> 17;
      float dither = (h >> 12) * (1.f / 1048576) - .5f;
      B *q = p + 3 * (y * W + x);
      for (int c = 0; c < 3; c++) {
        float a = q[c] / 255.f;
        float b = a + .097f * (a - .45f) * a * (1 - a) * 1.86f;
        b += (1 - b) * (g + white + veil * (c == 0 ? 1.f : .31f) +
                        light * (n < 90 ? 1 - c * .136f : .68f + c * .16f));
        q[c] = B(clamp(b * vig * 255.f + .5f + dither * 1.95f, 0.f, 255.f));
      }
    }
  }
}
