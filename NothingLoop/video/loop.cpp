#include <bits/stdc++.h>
#include <omp.h>
#include <embree4/rtcore.h>
using namespace std;
struct V {
  float x, y, z;
  V operator+(V a) const { return {x + a.x, y + a.y, z + a.z}; }
  V operator-(V a) const { return {x - a.x, y - a.y, z - a.z}; }
  V operator*(V a) const { return {x * a.x, y * a.y, z * a.z}; }
  V operator*(float a) const { return {x * a, y * a, z * a}; }
  float dot(V a) const { return x * a.x + y * a.y + z * a.z; }
  V unit() const { return *this * (1 / sqrtf(max(1.e-16f, dot(*this)))); }
};
V one{1, 1, 1};
float sat(float x) { return min(1.f, max(0.f, x)); }
float sq(float x) { return x * x; }
float smooth(float t) {
  t = sat(t);
  return t * t * (3 - 2 * t);
}
float sm(float a, float b, float x) { return smooth((x - a) / (b - a)); }
float gauss(float v) { return expf(-v * v); }
float length2(float x, float y) { return sqrtf(x * x + y * y); }
float hash1(unsigned i) {
  i ^= i >> 16;
  i *= 0x7feb352d;
  i ^= i >> 15;
  i *= 0x846ca68b;
  i ^= i >> 16;
  return (i >> 8) * (1.f / 16777216);
}
V mix(V a, V b, float u) { return a + (b - a) * u; }
struct Material {
  V albedo;
  float metal, rough;
};
struct Mesh {
  int i, np, nt, anim;
  Material mat[3];
  V *n[2];
};
Mesh meshes[520];
RTCScene scene;
using byte_t = unsigned char;
byte_t screens[3][3600 * 1620 * 3];
void setup() {
  auto device = rtcNewDevice("threads=8");
  if (!device)
    throw runtime_error("Embree device unavailable");
  scene = rtcNewScene(device);
  FILE *f = fopen("build/geo.bin", "rb");
  if (!f)
    throw runtime_error("Missing geometry");
  int count = 0;
  while (true) {
    Mesh m{};
    if (fread(&m, 76, 1, f) != 1)
      break;
    if (m.i < 0 || m.i >= 520 || m.nt < 1 || m.np < 1 || m.anim < 0 || m.anim > 1)
      throw runtime_error("Invalid mesh header");
    RTCGeometry g = rtcNewGeometry(device, RTC_GEOMETRY_TYPE_TRIANGLE);
    if (m.anim)
      rtcSetGeometryTimeStepCount(g, 2);
    void *idx = rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, m.nt);
    if (fread(idx, 12, m.nt, f) != size_t(m.nt))
      throw runtime_error("Short index buffer");
    for (int j = 0; j <= m.anim; j++) {
      void *p = rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, j, RTC_FORMAT_FLOAT3, 12, m.np);
      if (fread(p, 12, m.np, f) != size_t(m.np))
        throw runtime_error("Short position buffer");
      m.n[j] = new V[3 * m.nt];
      if (fread(m.n[j], 36, m.nt, f) != size_t(m.nt))
        throw runtime_error("Short normal buffer");
    }
    meshes[m.i] = m;
    rtcCommitGeometry(g);
    rtcAttachGeometryByID(scene, g, m.i);
    rtcReleaseGeometry(g);
    count += m.nt;
  }
  fclose(f);
  rtcCommitScene(scene);
  if (!count || rtcGetDeviceError(device) != RTC_ERROR_NONE)
    throw runtime_error("Embree scene failed");
  cerr << count << " triangles" << endl;
  int j = 0;
  for (string q : {"Chalk.raw", "Signal.raw", "Ink.raw"}) {
    ifstream in("build/" + q, ios::binary);
    if (!in.read((char *)screens[j++], sizeof screens[0]))
      throw runtime_error("Missing or incomplete wallpaper: " + q);
  }
}
struct Phone {
  int id;
  V target, X, Y, Z, orig;
  float height, dist, cx, cy, lift, light, gain, blur;
  float xmin, xmax, ymin, ymax;
  void read() {
    float yaw, tilt, roll;
    cin >> id >> target.x >> target.y >> target.z >> height >> dist >> yaw >> tilt >> roll >> cx >>
        cy >> lift >> light >> gain >> blur;
    yaw *= M_PI / 180;
    tilt *= M_PI / 180;
    roll *= M_PI / 180;
    V right{cosf(yaw), 0, -sinf(yaw)},
        up{-sinf(yaw) * sinf(tilt), cosf(tilt), -cosf(yaw) * sinf(tilt)};
    Z = {sinf(yaw) * cosf(tilt), sinf(tilt), cosf(yaw) * cosf(tilt)};
    X = right * cosf(roll) - up * sinf(roll);
    Y = up * cosf(roll) + right * sinf(roll);
    orig = target + Z * dist;
    xmin = ymin = 100;
    xmax = ymax = -100;
    for (int i = 0; i < 8; i++) {
      V r = V{i & 1 ? 37.f : -37.f, i & 2 ? 78.f : -78.f, i & 4 ? 8.f + 16 * lift : -5.f} - target;
      float z = dist / (max(1.f, dist - Z.dot(r)) * height);
      float u = X.dot(r) * z + cx, v = Y.dot(r) * z + cy;
      xmin = min(xmin, u);
      xmax = max(xmax, u);
      ymin = min(ymin, v);
      ymax = max(ymax, v);
    }
  }
  V cam(V a) const { return {X.dot(a), Y.dot(a), Z.dot(a)}; }
};
float rect(float x, float y, float w, float h, float r) {
  float a = fabsf(x) - w + r, b = fabsf(y) - h + r;
  return length2(max(a, 0.f), max(b, 0.f)) + min(0.f, max(a, b)) - r;
}
float box(float x, float w, float r) { return sm(w + r, w - r, fabsf(x)); }
float env(V R, float rough, float sweep) {
  float u = R.x - .34f * R.y, v = R.y + .34f * R.x;
  float width = .025f + rough * rough * 1.6f;
  float s1 = box(u + .62f - sweep * .31f, .165f, width) * sm(-.58f, .33f, v) * sm(-.53f, .18f, R.z);
  float s2 = box(u - .82f - sweep * .19f, .07f, width * .7f) * sm(-.92f, -.3f, v);
  float s3 = box(v - .76f, .22f, width) * sm(-.6f, .3f, R.z);
  float s4 = box(v + .93f, .085f, width * .6f);
  return .085f + .22f * sq(.5f + R.y * .5f) +
         (.75f - rough * .55f) * (4.6f * s1 + 6 * s2 + 2.3f * s3 + 1.6f * s4) +
         .57f * gauss((u + .36f - sweep * .19f) / (.12f + width)) * sm(-.9f, .45f, v);
}
float curve(float a) {
  a = max(0.f, a);
  if (a > .8f)
    a = .8f + (a - .8f) / (1 + 5 * (a - .8f));
  return sat(1.055f * powf(max(.0001f, a), .41666667f) - .055f);
}
V srgb(V a) { return {curve(a.x), curve(a.y), curve(a.z)}; }
V shade(const Phone &b, const RTCRayHit &h, V p, V view, float pix) {
  int id = h.hit.geomID;
  const auto &m = meshes[id];
  auto material = m.mat[b.id];
  auto norm = [&](int k) {
    V *q = m.n[k] + 3 * h.hit.primID;
    return q[0] + (q[1] - q[0]) * h.hit.u + (q[2] - q[0]) * h.hit.v;
  };
  V n = norm(0);
  if (m.anim)
    n = mix(n, norm(1), b.lift);
  n = n.unit();
  if (n.dot(view) < 0)
    n = n * (-1);
  V N = b.cam(n), D = b.cam(view), R = N * (2 * N.dot(D)) - D;
  float nv = sat(n.dot(view)), fres = sq(sq(1 - nv)) * (1 - nv);
  V pos = b.cam(p);
  float x = p.x, y = p.y;
  float gr = hash1((unsigned)(int)floorf(x * 36) * 35083u + (unsigned)(int)floorf(y * 36)) - .5f;
  float L = b.light;
  float diag = pos.x * .006f - pos.y * .004f;
  float a = material.rough, metal = material.metal;
  V col = material.albedo;
  float E = env(R, a, L - diag);
  float key = sat((N.y * .64f - N.x * .62f + N.z * .52f + .18f) * .85f);
  float rim = sat(N.x * .8f + N.y * .2f - N.z * .42f);
  float diffuse = .205f + .99f * key + .38f * rim;
  diffuse *= max(.44f, 1.f - .58f * diag + .12f * L);
  float ao = 1;
  if (id == 113) {
    int i = clamp((int)((.5f - x / 68.4f) * 1620), 0, 1619),
        j = clamp((int)((.5f - y / 152.f) * 3600), 0, 3599);
    const auto c = &screens[b.id][(j * 1620 + i) * 3];
    V s = V{float(c[0]), float(c[1]), float(c[2])} * (1.f / 255);
    float sheen = .24f * gauss((diag - .9f * L - .28f) / .21f) + .05f * E;
    return mix(s, one, sat(sheen * .7f + fres * .43f)) * b.gain;
  }
  if (id == 2 || (id >= 307 && id <= 312)) {
    float q = rect(x + 10.9f, y - 60.9f, 20, 10.52, 10);
    ao *= 1 - .58f * expf(-max(0.f, q) * 1.4f) - .14f * expf(-max(q, 0.f) * .34f);
    if (y < 2) {
      float hh = 1.1f + (1.1f + b.lift * 15.5f) * sq(sinf(3.14159f * sat((-y - 6.2f) / 57.5f)));
      float d = rect(x - 21.9f - hh * .21f, y + 35.2f + hh * .36f, 7.1f, 29.1f, 2);
      ao *= 1 - (.83f / (1 + .11f * hh)) * sm(hh * 1.72f, -hh * .44f, d);
      float cap = length2(x - 22.4f, y + 64.35f) - 6.7f;
      ao *= 1 - .71f * expf(-max(0.f, cap) * .82f);
    }
    diffuse *= 1.13f + .043f * gr;
    E *= .32f;
    if (b.id == 1 && id == 2) {
      diffuse *= 1.30f;
      col.z *= .72f;
    }
    if (b.id == 2 && id == 2)
      diffuse *= 1.20f;
  }
  if (id == 165) {
    float d = min(length2(x + 20.6f, y - 61.25f) - 9.12f, length2(x + 1.6f, y - 61.25f) - 8.32f);
    ao = 1 - .72f * expf(-max(0.f, d) * 2.25f);
    diffuse *= 1 + .11f * gr;
  }
  if (id == 2) {
    float sweep = sm(-.95f, .32f, diag + .32f * L);
    diffuse *= 1.07f - .16f * sweep;
    E += .31f * gauss((diag + .55f - .44f * L) / .265f);
  }
  if (id == 316) {
    float tx = (x - 21.9f) * 20.4f, ty = y * 21.5f;
    float w = cosf(tx + ty), z = sinf(tx - ty);
    float weave = (.22f * w + .15f * z + .22f * w * z + .105f * cosf(ty * 2) + .14f * gr) *
                  sm(.24f, .036f, pix);
    diffuse *= 1.35f + weave * 1.62f;
    E *= .19f;
    if (b.id != 0)
      col = col * 1.55f;
    ao *= 1 - .69f * expf(-max(0.f, length2(x - 21.9f, y + 64) - 6.15f) * 1.56f);
    ao *= sm(-6, -8.8f, y) * .64f + .36f;
    diffuse += sat(1 - nv) * .35f;
  }
  if (id == 418 || id == 415) {
    float ux = x - 21.9f, uy = y + 63.7f, ang = atan2f(uy, ux);
    float glint = cosf(ang * 2 + 1.8f * L + .93f + R.x * 2);
    E = .19f + .45f * sq(glint) + .85f * powf(sat(glint), 12) + E * .15f;
    E *= 1 + .17f * gr + .089f * cosf(140.f * length2(ux, uy)) * sm(.06f, .015f, pix);
  }
  if (metal > .5f)
    E *= .78f;
  float spec = .029f * (1 - metal) + fres * (.72f - .49f * a);
  if (id == 2)
    spec *= .76f;
  V lit = col * (diffuse * (1 - .69f * metal) + metal * (.17f + .72f * E)) +
          V{.97f, .99f, 1.f} * (E * spec);
  if ((id >= 172 && id <= 203) || (id >= 210 && id <= 241) || (id >= 283 && id <= 285) ||
      (id >= 289 && id <= 291)) {
    int j = (id >= 210 ? id - 38 : id);
    float ux = x + (x < -11 ? 20.6f : 1.6f), uy = y - 61.25f, rr = length2(ux, uy);
    float sw = ux * .107f - uy * .088f + D.x * .65f - L;
    float band = gauss((sw + .34f) / .18f) * .064f + gauss((sw + .56f) / .44f) * .032f;
    V glass = V{.83f, .92f, 1.1f} * (band * .49f + .026f * fres + .0006f);
    lit = lit * (j >= 192 && j <= 202 ? 1.65f : .19f) + glass;
    if (j >= 183 && j <= 190)
      lit = lit +
            V{.021f, .042f, .11f} * sq(sinf(rr * 3.3f + L)) * (.6f + .4f * sinf(ux + uy + L * 2));
    if (j == 191)
      lit = glass * .44f + col * .42f;
  }
  if (id == 0)
    lit = lit * (.94f + .036f * gr);
  if (id == 419)
    lit = lit * .22f;
  if (id == 4)
    lit = lit * .63f;
  return srgb(lit * (ao * b.gain));
}
struct Sample {
  V bg, bg2;
  int cnt;
  float shadow;
  Phone phones[12];
  void read() {
    cin >> bg.x >> bg.y >> bg.z >> bg2.x >> bg2.y >> bg2.z >> shadow >> cnt;
    if (!cin || cnt < 1 || cnt > 12)
      throw runtime_error("Invalid instance count");
    bg = bg * (1.f / 255);
    bg2 = bg2 * (1.f / 255);
    for (int i = 0; i < cnt; i++)
      phones[i].read();
    if (!cin)
      throw runtime_error("Short scene");
  }
  V trace(float u, float v, float &dof, int H) const {
    float shadowAmount = 0.f;
    for (int i = 0; i < cnt; i++) {
      auto &b = phones[i];
      if (u < b.xmin || u > b.xmax || v < b.ymin || v > b.ymax)
        continue;
      V dir = (b.X * (u - b.cx) + b.Y * (v - b.cy)) * (b.height / b.dist) - b.Z;
      auto o = b.orig;
      RTCRayHit h;
      h.ray = {o.x, o.y, o.z, .01f, dir.x, dir.y, dir.z, b.lift, b.dist + 220.f, ~0u, 0, 0};
      h.hit.geomID = RTC_INVALID_GEOMETRY_ID;
      rtcIntersect1(scene, &h);
      if (h.hit.geomID == RTC_INVALID_GEOMETRY_ID)
        continue;
      dof = min(12.f, fabsf(h.ray.tfar - b.dist) * b.blur) * H / 1080;
      return shade(b, h, o + dir * h.ray.tfar, dir.unit() * (-1.f), b.height / H);
    }
    if (shadow > 0)
      for (int i = 0; i < cnt; i++) {
        auto &b = phones[i];
        float xx = (u - b.cx) * b.height, yy = (v - b.cy) * b.height + 79;
        shadowAmount +=
            .22f * gauss(xx / 40) * gauss(yy / 5) + .12f * gauss((xx - 6) / 55) * gauss(yy / 11);
      }
    return mix(bg, bg2, sat(.52f - .56f * v + .22f * u + .27f * (u * u + v * v))) *
           (1.f - shadowAmount * shadow);
  }
};
int main() {
  setup();
  string file;
  int W, H, ns;
  while (cin >> file >> W >> H >> ns) {

    if (W != 1920 || H != 1080 || ns < 1 || ns > 16)
      throw runtime_error("Invalid frame parameters");
    Sample s[64];
    for (int i = 0; i < ns * 4; i++)
      s[i].read();
    if (!cin)
      throw runtime_error("Short scene");
    vector<V> frame(H * W);
    vector<float> focus(W * H);
    vector<byte_t> out(W * H * 3);
#pragma omp parallel for schedule(dynamic, 3)
    for (int y = 0; y < H; y++)
      for (int x = 0; x < W; x++) {
        int j = y * W + x;
        V c = {};
        float r = 0;
        for (int k = 0; k < ns; k++) {
          float dx = (k + .5f) / ns - .5f, dy = ((k * (ns == 4   ? 3
                                                       : ns == 8 ? 5
                                                       : ns == 6 ? 5
                                                       : ns == 3 ? 2
                                                                 : 7)) %
                                                     ns +
                                                 .5f) /
                                                    ns -
                                                .5f;
          if (ns == 4) {
            int a[] = {1, 3, 0, 2};
            dx = (a[k] - 1.5f) * .25f;
            dy = (k - 1.5f) * .25f;
          }
          if (ns == 8) {
            int a[] = {3, 6, 1, 4, 7, 2, 5, 0};
            dy = (a[k] - 3.5f) / 8;
          }
          if (ns == 6) {
            int a[] = {2, 5, 0, 3, 1, 4};
            dy = (a[k] - 2.5f) / 6;
          }
          c = c + s[4 * k + int(4 * hash1(1597u * j + 511u * k))].trace(
                      (x + .5f + dx - W * .5f) / H, (H * .5f - y - .5f - dy) / H, r, H);
        }
        frame[j] = c * (1.f / ns);
        focus[j] = r;
      }
#pragma omp parallel for schedule(dynamic, 5)
    for (int y = 0; y < H; y++)
      for (int x = 0; x < W; x++) {
        int j = y * W + x;
        V c = frame[j];
        float d = focus[j];
        if (d > .52f) {
          int m = 1, b = int(d + .5f);
          for (int v = -b; v <= b; v++)
            for (int u = -b; u <= b; u++) {
              if (u * u + v * v > sq(d + .47f) || y + v < 0 || y + v >= H || x + u < 0 ||
                  x + u >= W)
                continue;
              c = c + frame[j + v * W + u];
              m++;
            }
          c = c * (1.f / m);
        }
        float noise = hash1(j * 109u) * 1.23f - .115f;
        auto q = [noise](float f) { return byte_t(clamp(f * 255 + noise, 0.f, 255.f)); };
        out[3 * j] = q(c.x);
        out[3 * j + 1] = q(c.y);
        out[3 * j + 2] = q(c.z);
      }
    ofstream os(file + ".tmp", ios::binary);
    os.write((char *)out.data(), out.size());
    os.close();
    if (!os || rename((file + ".tmp").c_str(), file.c_str()) != 0)
      throw runtime_error("Cannot store frame");
    cout << file << endl;
  }
}
