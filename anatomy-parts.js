import { Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { gunzipSync } from "three/examples/jsm/libs/fflate.module.js";
import { crankMM } from "./engine-report.json";
import { master } from "./abs-index.json";
import systems from "./dist/systems/index.json";

const retired = new Set(Object.values(systems).flatMap((x) => x.retire));
const names = {
  cooling: "Cooling",
  cabin: "Cabin",
  fuel: "Fuel delivery",
  intake: "Intake",
  emissions: "Emissions",
  exhaust: "Exhaust",
  transmission: "5-speed automatic",
  drivetrain: "AWD & axles",
  differential: "Differentials",
  hvac: "HVAC",
  lighting: "Lighting",
  electrical: "Electrical",
  wiring: "Wiring",
};

// Keep motion after suspension. Its refined parts take the original IDs.
const files = [
  "structure",
  "frames",
  "suspension",
  "motion",
  "brake-control",
  "abs",
  "epb",
  "upstream",
  "front-mount",
  "ez36",
  "ez36-internals",
  "ez36-timing",
  "ez36-valves",
  "ez36-oil",
  ...Object.keys(systems),
];
const vehicle = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
const offsets = {
  ez36: vehicle(crankMM),
  "ez36-internals": vehicle(crankMM),
  "ez36-timing": vehicle(crankMM),
  "ez36-oil": vehicle(crankMM),
  "ez36-valves": vehicle(crankMM),
  "brake-control": vehicle(master),
};

function system(file, { occurrence: id, layer, part, groupID }) {
  if (retired.has(id)) return;
  if (systems[file]) return names[groupID] || groupID;
  switch (file) {
    case "structure":
      if (layer === "datum") return;
      // The shell's cosmetic closures would conceal the installed underbody.
      if (/^ref\.(apron[12]|shield[12][01])$/.test(id)) return;
      if (layer === "wheel") {
        if (/\.(rotor|disc\.shadow|wear\d+|caliper)$/.test(id)) return;
        return "Wheels";
      }
      return /\.(backrest|post|rest|liner|inner\.A|dash|binnacle|rearview|steering|load\.cover|headliner)/.test(
        id,
      )
        ? "Cabin"
        : "Body";
    case "frames":
      if (id.startsWith("structure.pitch.")) return;
      if (part === "rack") return "Steering";
      if (part === "h6" || part === "mount") return "Mounts";
      return "Structure";
    case "suspension":
    case "motion":
      if (part === "sensor") return "Wheels"; // TPMS, separate from ABS
      if (part === "parking") return "Parking brake";
      if (part === "tie") return "Steering";
      if (["rotor", "shield", "pads", "caliper"].includes(part))
        return "Brakes";
      return "Suspension";
    case "brake-control":
      return "Brakes";
    case "abs":
      return "ABS";
    case "epb":
      if (groupID === "tank") return "Fuel tank";
      if (groupID === "exhaust") return "Exhaust";
      return "Parking brake";
    case "upstream":
      return "Exhaust";
    case "front-mount":
      return "Mounts";
    case "ez36-internals":
    case "ez36-oil":
    case "ez36-valves":
    case "ez36-timing":
    case "ez36":
      return "Engine";
  }
}

function label(file, { occurrence, channel, part }) {
  if (["structure", "frames", "suspension", "motion"].includes(file)) {
    const words = occurrence
      .split(".")
      .slice(1)
      .join(" ")
      .replace(/([a-z])([A-Z0-9])/g, "$1 $2")
      .replace(/\bLH\b/g, "left")
      .replace(/\bRH\b/g, "right")
      .replace(/\bub\b/g, "underbody")
      .replace(/\btpms\b/g, "TPMS");
    return words[0].toUpperCase() + words.slice(1);
  }
  return channel && channel !== "centre" ? channel + " · " + part : part;
}

async function assemble() {
  const loader = new GLTFLoader();
  const scenes = await Promise.all(
    files.map(async (file) => {
      if (file !== "ez36" && !systems[file])
        return (await loader.loadAsync("./assets/" + file + ".glb")).scene;
      const response = await fetch(
        systems[file] ? "./systems/" + file + ".bin" : "./assets/ez36.bin",
      );
      if (!response.ok)
        throw Error(file + " unavailable (" + response.status + ")");
      const bytes = gunzipSync(new Uint8Array(await response.arrayBuffer()));
      return (await loader.parseAsync(bytes.buffer, "./assets/")).scene;
    }),
  );
  const parts = new Map(),
    seats = new Map();
  for (const [i, scene] of scenes.entries()) {
    const file = files[i];
    // The published files are flat. Keep local rotations, scales and wheel offsets.
    for (const mesh of scene.children) {
      const d = mesh.userData,
        id = d.occurrence;
      if (!mesh.isMesh || !id)
        throw Error("Unexpected anatomy node in " + file);
      const category = system(file, d);
      if (!category) continue;
      if (parts.has(id) && file !== "motion")
        throw Error("Duplicate part " + id);
      if (d.replaces) parts.delete(d.replaces);
      if (offsets[file]) mesh.position.add(offsets[file]);
      if (file === "structure") {
        const mat = mesh.material;
        if (mat.name.includes("Ice silver metallic")) mat.color.set(0x637689);
        if (/^ref\.(LH|RH)\.(backrest|rest)\d+$/.test(id)) {
          if (!seats.has(mat)) {
            const dark = mat.clone();
            dark.color.set(0x453f40);
            dark.roughness = 0.84;
            seats.set(mat, dark);
          }
          mesh.material = seats.get(mat);
        }
      }
      if (systems[file]) d.phase = systems[file].phase;
      d.system = category;
      d.label = label(file, d);
      mesh.updateMatrix();
      parts.set(id, mesh);
    }
    scene.clear();
  }
  return Array.from(parts.values());
}

let pending;
export async function loadAnatomy() {
  return (pending ??= assemble().catch((error) => {
    pending = undefined;
    throw error;
  }));
}
