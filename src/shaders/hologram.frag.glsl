precision highp float;

varying vec2 vUv;
varying vec3 vNormal;
varying vec3 vViewPos;
varying vec3 vWorldPos;

uniform float uTime;
uniform vec3 uColorPrimary;
uniform vec3 uColorAccent;
uniform float uScanDensity;

void main() {
  vec3 normal = normalize(vNormal);
  vec3 viewDir = normalize(vViewPos);
  float fresnel = pow(1.0 - abs(dot(normal, viewDir)), 2.2);

  float scanline = 0.5 + 0.5 * sin(vWorldPos.y * uScanDensity - uTime * 5.0);
  float sweep = smoothstep(0.86, 1.0, sin(vWorldPos.y * 5.0 - uTime * 2.2));
  float flicker = 0.92 + 0.08 * sin(uTime * 19.0 + vWorldPos.x * 7.0);

  vec3 col = mix(uColorPrimary, uColorAccent, fresnel * 0.8 + sweep * 0.5);
  col *= (0.55 + 0.45 * scanline + sweep * 0.65) * flicker;

  float alpha = clamp(0.28 + fresnel * 0.68 + sweep * 0.25, 0.15, 0.95);
  gl_FragColor = vec4(col, alpha);
}
