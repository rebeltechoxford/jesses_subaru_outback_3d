import {
  DataTexture,
  RepeatWrapping,
  LinearFilter,
  LinearMipmapLinearFilter,
  Box3,
  Vector3,
} from "three";

// Only complete occurrences are included. A long rear harness or an underfloor
// pipe would force the camera to frame the whole car.
const systems = new Set([
  "Engine",
  "Intake",
  "Emissions",
  "Cooling",
  "Mounts",
  "Power steering",
  "Wiring",
  "Electrical",
  "Brakes",
  "ABS",
  "HVAC",
  "Fuel delivery",
  "Suspension",
  "Structure",
  "Lighting",
]);
export function underHood(m) {
  const id = m.userData.occurrence;
  if (id === "ref.cowl" || id.startsWith("brake.booster.")) return true;
  if (!systems.has(m.userData.system)) return false;
  const box = new Box3().setFromObject(m);
  const c = box.getCenter(new Vector3());
  // The anatomy root is in decimetres. Z points toward the front bumper.
  return (
    box.min.z > -4.2 &&
    box.max.z < 9.7 &&
    c.y > 3.55 &&
    Math.abs(c.x) < 7.75 &&
    !m.userData.occurrence.startsWith("p11.Structure.")
  );
}

function grain() {
  let seed = 1763;
  const bytes = new Uint8Array(256 * 256 * 4);
  for (let i = 0; i < bytes.length; i++) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    bytes[i] = seed >>> 24;
  }
  const t = new DataTexture(bytes, 256, 256);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.magFilter = LinearFilter;
  t.minFilter = LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}

// Add a light, uneven powder deposit to the existing base, roughness and
// metalness maps. Vehicle-space sampling keeps it fixed while orbiting.
export function serviceFinish(panel, refresh) {
  const row = document.createElement("label");
  row.style.cssText =
    "display:flex;align-items:center;gap:8px;margin-top:6px;font-size:13px;color:#d4deeb";
  row.innerHTML =
    '<input style="flex:none;min-width:16px;accent-color:#ff9a47" type="checkbox" data-service> In-service finish';
  row.hidden = true;
  panel.append(row);
  const toggle = row.firstChild;
  toggle.checked =
    new URLSearchParams(window.location.search).get("finish") !== "clean";
  toggle.onchange = refresh;
  const cache = new Map(),
    changed = new Map();
  let noise;
  function coat(base) {
    if (cache.has(base)) return cache.get(base);
    const mat = base.clone();
    noise ??= grain();
    mat.customProgramCacheKey = () => "UnderhoodDust1";
    mat.onBeforeCompile = (s) => {
      s.uniforms.bayGrain = { value: noise };
      s.vertexShader =
        "varying vec3 bayPoint;\n" +
        s.vertexShader.replace(
          "#include <project_vertex>",
          "#include <project_vertex>\n bayPoint=(modelMatrix*vec4(transformed,1.)).xyz;",
        );
      s.fragmentShader =
        "uniform sampler2D bayGrain; varying vec3 bayPoint;\n" +
        s.fragmentShader.replace(
          "#include <normal_fragment_maps>",
          `#include <normal_fragment_maps>
        vec3 bn = inverseTransformDirection(normal,viewMatrix);
        vec2 st=bayPoint.xz+bayPoint.y*vec2(.65,.83);
        float broad=texture2D(bayGrain,st*.034).r;
        float mottling=texture2D(bayGrain,st*.185).g;
        float grains=texture2D(bayGrain,st*1.36).b;
        float dust=(.19+.81*max(0.,bn.y))*
          (.035+.19*broad*mottling+.16*grains+.24*smoothstep(.79,.98,grains));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.24,.209,.174),dust);
        roughnessFactor=mix(roughnessFactor,.89,dust);
        metalnessFactor*=1.-dust;
        `,
        );
    };
    cache.set(base, mat);
    return mat;
  }
  return {
    clear() {
      for (const [m, base] of changed)
        if (m.material === cache.get(base)) m.material = base;
      changed.clear();
    },
    show(section, parts, original) {
      row.hidden = ![
        "Battery",
        "Battery and fuses",
        "Engine bay",
        "Engine fuses",
        "Fan & DRL",
        "Generator",
      ].includes(section);
      if (row.hidden || !toggle.checked) return;
      for (const m of parts) {
        const base = original.get(m);
        if (
          !m.visible ||
          !base.isMeshStandardMaterial ||
          m.material !== base ||
          base.transparent
        )
          continue;
        changed.set(m, base);
        m.material = coat(base);
      }
    },
  };
}
