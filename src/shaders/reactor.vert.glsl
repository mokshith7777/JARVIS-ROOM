varying vec2 vUv;
varying vec3 vNormal;
varying vec3 vViewPos;

uniform float uTime;

void main() {
  vUv = uv;
  vec3 displaced = position + normal * (sin(uTime * 3.0 + position.y * 8.0) * 0.004);
  vec4 mvPosition = modelViewMatrix * vec4(displaced, 1.0);
  vViewPos = -mvPosition.xyz;
  vNormal = normalize(normalMatrix * normal);
  gl_Position = projectionMatrix * mvPosition;
}
