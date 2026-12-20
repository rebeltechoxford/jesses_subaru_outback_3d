import { BufferGeometry, Mesh, MeshStandardMaterial, Vector3 } from "three";
import { coverStudy } from "./cover-study.js";
import {
  driveStudy,
  mountStudy,
  jointStudy,
  saddleStudy,
  braceStudy,
} from "./fit-study.js";
import { threadStudy } from "./thread-study.js";
import { flangeStudy } from "./flange-study.js";
import tools from "./dist/switch-tools.json";

const stations = [
  [
    "Installed branch",
    [-290, -68, -43],
    3.6,
    "448 mm to the right-hand loom · 11.32 mm minimum gap to filter and cup",
  ],
  [
    "E11 terminal",
    [-206, -141, -117],
    0.73,
    "Natural sleeve · Green wire with orange stripe · Estimated Ø 2.06 mm",
  ],
  [
    "Rocker cover clip",
    [-384, 29, -32],
    0.76,
    "Dark spiral wrap · Estimated Ø 5.6 mm · Clip shape provisional",
  ],
  [
    "Coil harness junction",
    [-388, 29, 51],
    1.08,
    "Branch joins the bundled feed · Conductor inside loom omitted",
  ],
];
const presets = {
  loom: [0, 1, 2, 3],
  small: [0, 20, 40, 60, 100, 120, 140, 160],
  special: [0, 20, 40, 60, 100, 130, 160],
  deep: [0, 20, 40, 60, 100, 130, 160],
  foot: [0, 1, 2, 3, 4, 5],
  tilt: [0, 5, 10, 15, 20, 25, 30],
  spacing: [0, 1, 2, 3, 4, 5, 6, 7, 8],
};
export const reviewModes = [
  ...Object.keys(presets),
  "flange",
  "flangeLH",
  "threads",
  "mounts",
  "joint",
  "saddle",
  "brace",
  "drive",
  "cover",
  "seal",
  "axis",
];
export function createReview(
  key,
  { stage, cleanup, tool, mm, center, crank, frame, cam, ui },
) {
  if (key === "saddle")
    return saddleStudy({ mm, crank, frame, ui, stage, cleanup });
  if (key === "brace") return braceStudy({ mm, frame, ui, stage, cleanup });
  if (key === "joint") return jointStudy({ mm, frame, ui, cleanup });
  if (key === "mounts") return mountStudy({ mm, frame, ui, stage, cleanup });
  if (key === "drive")
    return driveStudy({ mm, crank, frame, ui, stage, cleanup });
  if (key === "threads") return threadStudy({ mm, crank, frame, ui, cleanup });
  if (key === "flange" || key === "flangeLH")
    return flangeStudy({
      mm,
      crank,
      frame,
      ui,
      bank: key === "flangeLH" ? "LH" : "RH",
    });
  if (["cover", "seal", "axis"].includes(key))
    return coverStudy(key, { stage, cleanup, mm, crank, frame, ui });
  const loom = key === "loom",
    pitch = key === "tilt",
    offset = key === "spacing",
    foot = key === "foot";
  const variable = pitch || offset;
  const samples = loom ? stations : variable ? tools[key] : tools[key].samples;
  const contacts = new Set(loom ? [] : samples.flatMap((row) => row.hits));
  const focus = new Map();
  const highlight = new MeshStandardMaterial({
    color: 0xff8149,
    emissive: 0x4d1004,
    metalness: 0.38,
    roughness: 0.42,
  });
  cleanup.push(highlight);
  let shape;
  if (!loom) {
    const [v, f] = tools[variable ? "special" : key].mesh;
    const g = new BufferGeometry().setFromPoints(v.map(mm));
    g.setIndex(f.flat());
    g.computeVertexNormals();
    cleanup.push(g);
    tool.flatShading = true;
    shape = new Mesh(g, tool);
    stage.add(shape);
  }
  const say = (name, msg) => {
    ui.querySelector("[data-" + name + "]").textContent = msg;
  };
  let height;
  return {
    get height() {
      return height;
    },
    stops: presets[key],
    max: samples.length - 1,
    initial: pitch ? 15 : offset ? 4 : 0,
    includes(id) {
      return (
        contacts.has(id) ||
        (!loom &&
          /^ez\.RH\.(cover\.|valve\.cover|cylinder\.head|exhaust\.mounting\.face|cam\.carrier\.0\.-1\.hex)/.test(
            id,
          )) ||
        (loom &&
          (id.startsWith("p06.e11.") ||
            [
              "ez.RH.coil.feed",
              "ez.RH.harness.trunk",
              "ez.RH.valve.cover",
            ].includes(id)))
      );
    },
    omit(id) {
      return (
        (variable || key === "small") &&
        (id.startsWith("oil.switch.") ||
          /pressure\.(terminal|connector|switch)/.test(id) ||
          (offset && /pressure\.(boss|port)/.test(id)))
      );
    },
    register(id, o, shell) {
      if (/crankcase|valve\.cover/.test(id)) o.material = shell;
      if (contacts.has(id)) focus.set(id, [o, o.material]);
    },
    position(i, wide, refit, initial) {
      let target, dir;
      if (loom) {
        const [name, p, h, detail] = stations[i];
        say("phase", i + 1 + " / 4 · " + name);
        say("gap", detail);
        say("limit", "E11 · Estimated route and clip position");
        target = crank.clone().add(mm(wide ? stations[0][1] : p));
        height = wide ? stations[0][2] : h;
        dir =
          i === 1 && !wide
            ? new Vector3(-0.27, -0.38, 1)
            : new Vector3(-1, 0.04, 0.18);
      } else {
        const { value, hits, blocked, dx } = samples[i];
        const bad = hits.length > 0;
        const shift = offset
          ? samples[i].offset
          : foot || pitch
            ? [0, 0, 0]
            : [-value, 0, 0];
        shape.position.copy(center).add(mm(shift));
        shape.rotation.set(
          foot ? (value * Math.PI) / 180 : 0,
          0,
          pitch ? (-value * Math.PI) / 180 : 0,
        );
        tool.color.setHex(bad ? 0xde4037 : 0x41c9ed);
        for (const [id, [o, mat]] of focus) {
          o.material = hits.includes(id) ? highlight : mat;
        }
        const labels = [
          ...new Set(
            hits.map((id) =>
              id.includes("oil.cooler.plate")
                ? "cooler plates"
                : id.replace(/^ez\.(centre\.)?/, "").replaceAll(".", " "),
            ),
          ),
        ];
        say(
          "phase",
          offset
            ? value + " mm axis spacing · Worst pose at " + dx + " mm"
            : pitch
              ? "Socket pitch · " + value + "°"
              : foot
                ? "Jaw position · " + value + "°"
                : (key === "small"
                    ? "4300H-24"
                    : key === "special"
                      ? "4300H-26"
                      : "4300M-26") +
                  " · " +
                  value +
                  " mm out",
        );
        say(
          "gap",
          offset
            ? blocked + " of 161 positions blocked"
            : bad
              ? hits.length +
                " contact" +
                (hits.length === 1 ? "" : "s") +
                " · " +
                labels.slice(0, 3).join(", ") +
                (labels.length > 3 ? " + more" : "")
              : samples[i].gap != null
                ? samples[i].gap.toFixed(2) +
                  " mm modeled gap · " +
                  samples[i].neighbor
                    .replace(/^ez\.(centre\.)?/, "")
                    .replaceAll(".", " ")
                : "No surface contact at this position",
        );
        say(
          "limit",
          key === "small"
            ? "24 mm comparison · Switch omitted · Original hex unknown"
            : variable
              ? "Hypothetical tool axis · Switch omitted · Installed position unchanged"
              : foot
                ? "540/26 · Seated only · Drive and swing omitted"
                : "Estimated profile · E11 detached · Fit study only",
        );
        target = center
          .clone()
          .add(
            mm(
              wide
                ? [-69, 0, -21]
                : [shift[0] - (foot ? 8 : 29), shift[1], shift[2] - 5],
            ),
          );
        height = wide ? 3.65 : foot ? 1.32 : 1.63;
        dir = foot ? new Vector3(-1, 0.03, 0.36) : new Vector3(-0.34, 0.24, 1);
      }
      if (refit)
        frame(
          target.multiplyScalar(10),
          height,
          (initial || loom
            ? dir.normalize()
            : cam.getWorldDirection(new Vector3()).negate()
          ).multiplyScalar(78),
        );
    },
  };
}
