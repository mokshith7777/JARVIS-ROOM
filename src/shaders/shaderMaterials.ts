import * as THREE from 'three';
import reactorVert from './reactor.vert.glsl?raw';
import reactorFrag from './reactor.frag.glsl?raw';
import hologramVert from './hologram.vert.glsl?raw';
import hologramFrag from './hologram.frag.glsl?raw';
import portalVert from './portal.vert.glsl?raw';
import portalFrag from './portal.frag.glsl?raw';

export interface StudioShaders {
  reactorCore: THREE.ShaderMaterial;
  jarvisHalo: THREE.ShaderMaterial;
  hologramGlobe: THREE.ShaderMaterial;
  doomCrystal: THREE.ShaderMaterial;
  portalVortex: THREE.ShaderMaterial;
  update: (elapsedSeconds: number) => void;
}

export function createStudioShaders(): StudioShaders {
  const reactorCore = new THREE.ShaderMaterial({
    vertexShader: reactorVert,
    fragmentShader: reactorFrag,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    uniforms: {
      uTime: { value: 0 },
      uColorCore: { value: new THREE.Color(0x38bdf8) },
      uColorRim: { value: new THREE.Color(0xe0f2fe) },
      uIntensity: { value: 1.35 }
    }
  });

  const jarvisHalo = new THREE.ShaderMaterial({
    vertexShader: reactorVert,
    fragmentShader: reactorFrag,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
      uColorCore: { value: new THREE.Color(0xff1744) },
      uColorRim: { value: new THREE.Color(0xff6b6b) },
      uIntensity: { value: 1.25 }
    }
  });

  const hologramGlobe = new THREE.ShaderMaterial({
    vertexShader: hologramVert,
    fragmentShader: hologramFrag,
    transparent: true,
    wireframe: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    uniforms: {
      uTime: { value: 0 },
      uColorPrimary: { value: new THREE.Color(0xff1744) },
      uColorAccent: { value: new THREE.Color(0x38bdf8) },
      uScanDensity: { value: 48.0 }
    }
  });

  const doomCrystal = new THREE.ShaderMaterial({
    vertexShader: hologramVert,
    fragmentShader: hologramFrag,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    uniforms: {
      uTime: { value: 0 },
      uColorPrimary: { value: new THREE.Color(0x10b981) },
      uColorAccent: { value: new THREE.Color(0x6ee7b7) },
      uScanDensity: { value: 36.0 }
    }
  });

  const portalVortex = new THREE.ShaderMaterial({
    vertexShader: portalVert,
    fragmentShader: portalFrag,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
      uColorOuter: { value: new THREE.Color(0x0ea5e9) },
      uColorInner: { value: new THREE.Color(0xff2a4b) },
      uOpacity: { value: 0.65 }
    }
  });

  return {
    reactorCore,
    jarvisHalo,
    hologramGlobe,
    doomCrystal,
    portalVortex,
    update(elapsedSeconds: number): void {
      reactorCore.uniforms.uTime.value = elapsedSeconds;
      jarvisHalo.uniforms.uTime.value = elapsedSeconds;
      hologramGlobe.uniforms.uTime.value = elapsedSeconds;
      doomCrystal.uniforms.uTime.value = elapsedSeconds;
      portalVortex.uniforms.uTime.value = elapsedSeconds;
    }
  };
}
