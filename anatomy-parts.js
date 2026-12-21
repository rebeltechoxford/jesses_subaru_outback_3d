import { Vector3 } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { gunzipSync } from "three/examples/jsm/libs/fflate.module.js";
import { crankMM } from "./engine-report.json";
import { master } from "./abs-index.json";
import systems from "./dist/systems/index.json";

const sections = {
  "FU(H6DO)-15": "Filler",
  "FU(H6DO)-16, -73 and -74": "Pump",
  "FU(H6DO)-69, -71": "Level senders",
  "FU-04653 · FU-05016": "Injection",
  "FU-05076 · FU-05081": "Lines",
  "FU-05148 · FU-05056": "Tank",
  "EC(H6DO)-10, -19 · FU-04653": "Engine ventilation",
  "EC(H6DO)-6 · FU-05076": "Canister",
  "WI-15 · WI-25393": "Engine fuses",
  "WI-15, WI-72, WI-215 · Battery": "Battery and box",
  "WI-16 · WI-24813": "Cabin fuses",
  "WI-215 · WI-25594 · B14": "Starter",
  "WI-241, WI-242 · WI-25613": "Controllers",
  "WI-154 to WI-156 · WI-234 and WI-235": "Front lamps",
  "WI-262, WI-263 · WI-25623": "Rear circuits",
  "WI-229, WI-235, WI-242": "Bulkhead",
  "WI-234, WI-235, WI-247, WI-248 · WI-25611, WI-25617": "Engine harness",
  "WI-69 to WI-71 · CAN bus": "CAN bus",
  "WI-72 · WI-25448 · WI-215": "Power and ground",
};
const retired = new Set(Object.values(systems).flatMap((x) => x.retire));
const names = {
  steering: "Power steering",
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
const defaultFiles = [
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
      if (part === "rack") return "Power steering";
      if (part === "h6" || part === "mount") return "Mounts";
      return "Structure";
    case "suspension":
    case "motion":
      if (part === "sensor") return "Wheels"; // TPMS, separate from ABS
      if (part === "parking") return "Parking brake";
      if (part === "tie") return "Power steering";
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

import { engineBytes, driveSurfaces } from "./engine-download.js";

export async function assemble(files = defaultFiles) {
  const loader = new GLTFLoader();
  const scenes = await Promise.all(
    files.map(async (file) => {
      if (file !== "ez36" && !systems[file])
        return (await loader.loadAsync("./assets/" + file + ".glb")).scene;
      if (file === "ez36")
        return driveSurfaces((await loader.parseAsync((await engineBytes()).buffer, "./assets/")).scene);
      const response = await fetch("./systems/" + file + ".bin");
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
      if (systems[file]) {
        d.phase = systems[file].phase;
        d.section ||= sections[d.drawing];
        if (file === "electric11" && d.drawing.includes(" · Battery"))
          d.section = id.includes("box") ? "Engine fuses" : "Battery";
      }
      if (category === "Power steering" && !d.section)
        d.section =
          file === "frames" || id.endsWith(".rack") ? "Rack" : "Tie rods";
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
