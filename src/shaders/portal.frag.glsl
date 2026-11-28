precision highp float;

varying vec2 vUv;

uniform float uTime;
uniform vec3 uColorOuter;
uniform vec3 uColorInner;
uniform float uOpacity;

void main() {
  vec2 centered = (vUv - 0.5) * 2.0;
  float dist = length(centered);
  float angle = atan(centered.y, centered.x);

  float spiral = sin(angle * 6.0 - uTime * 3.5 + dist * 10.0) * 0.5 + 0.5;
  float rings = sin(dist * 16.0 - uTime * 4.5) * 0.5 + 0.5;
  float rays = pow(0.5 + 0.5 * cos(angle * 12.0 + uTime * 1.4), 3.0);

  float edgeFade = smoothstep(1.0, 0.22, dist);
  float coreGlow = exp(-dist * 2.8);

  vec3 color = mix(uColorOuter, uColorInner, clamp(coreGlow + spiral * 0.35, 0.0, 1.0));
  color += uColorInner * rays * 0.35 * edgeFade;
  color *= 0.65 + 0.55 * rings;

  float alpha = edgeFade * (0.28 + 0.55 * spiral + 0.35 * coreGlow) * uOpacity;
  gl_FragColor = vec4(color, clamp(alpha, 0.0, 0.92));
}
