precision highp float;

varying vec2 vUv;
varying vec3 vNormal;
varying vec3 vViewPos;

uniform float uTime;
uniform vec3 uColorCore;
uniform vec3 uColorRim;
uniform float uIntensity;

float plasmaWave(vec2 p, float t) {
  float v = 0.0;
  v += sin(p.x * 10.0 + t * 2.4);
  v += sin((p.y * 10.0 + t * 1.8) * 0.9);
  v += sin((p.x + p.y) * 8.0 - t * 2.1);
  vec2 c = p - 0.5;
  v += sin(length(c) * 18.0 - t * 3.6);
  return 0.5 + 0.5 * sin(v * 0.85);
}

void main() {
  vec3 normal = normalize(vNormal);
  vec3 viewDir = normalize(vViewPos);
  float fresnel = pow(1.0 - max(dot(normal, viewDir), 0.0), 2.4);

  float plasma = plasmaWave(vUv, uTime);
  float pulse = 0.85 + 0.15 * sin(uTime * 4.2);

  vec3 color = mix(uColorCore, uColorRim, clamp(fresnel * 1.25 + plasma * 0.35, 0.0, 1.0));
  color *= (0.75 + plasma * 0.55) * pulse * uIntensity;

  float alpha = clamp(0.68 + fresnel * 0.32, 0.0, 1.0);
  gl_FragColor = vec4(color, alpha);
}
