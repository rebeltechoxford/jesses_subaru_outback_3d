import {
  Vector3,
  Quaternion,
  Mesh,
  MeshStandardMaterial,
  BufferGeometry,
  SphereGeometry,
  MeshBasicMaterial,
} from "three";
import mounts from "./dist/mount-limits.json";
import tools from "./dist/exhaust-drive.json";
import offsets from "./dist/drive-offsets.json";
import path from "./dist/exhaust-threads.json";

const say = (ui, key, text) => {
  ui.querySelector("[data-" + key + "]").textContent = text;
};
const material = (cleanup, color, config = {}) => {
  const mat = new MeshStandardMaterial({
    color,
    metalness: 0.38,
    roughness: 0.36,
    ...config,
  });
  cleanup.push(mat);
  return mat;
};
const picker = (ui, options) => {
  const select = ui.querySelector("[data-compare] select");
  select.replaceChildren(
    ...options.map((name, i) => new Option(name, String(i))),
  );
  return select;
};
const camera = (frame, target, size, dir) =>
  frame(
    target.multiplyScalar(10),
    size,
    new Vector3(...dir).normalize().multiplyScalar(78),
  );

export function mountStudy({ mm, frame, ui, stage, cleanup }) {
  const titles = [
    "LH ear · Crank −",
    "RH ear · Crank +",
    "Brake pipe · Supports −",
    "LH bridge · Supports +",
  ];
  const labels = [
    "Shell / LH ear",
    "Shell / RH ear",
    "Intake runner / brake pipe",
    "Ignition coil / bridge",
  ];
  const station = picker(ui, titles);
  const moving = material(cleanup, 0xe79836),
    fixed = material(cleanup, 0x3989b0);
  const warning = material(cleanup, 0xdf4432, { emissive: 0x620b06 });
  const geometry = new SphereGeometry(0.0018, 20, 12);
  cleanup.push(geometry);
  const dot = new Mesh(geometry, warning);
  warning.transparent = true;
  warning.depthTest = false;
  warning.depthWrite = false;
  const outlineMat = new MeshBasicMaterial({
    color: 0xffffff,
    transparent: true,
    depthTest: false,
    depthWrite: false,
  });
  cleanup.push(outlineMat);
  const outline = new Mesh(geometry, outlineMat);
  outline.scale.setScalar(1.38);
  outline.renderOrder = 99;
  dot.renderOrder = 100;
  stage.add(dot, outline);
  const related = new Set(mounts.cases.flatMap((c) => c.allPairs.flat()));
  const includes = (id) =>
    related.has(id) ||
    (id.startsWith("fit.") && id !== "fit.centre.bonded.cushion");
  const objects = [];
  let height, current, samples, first;
  function configure() {
    current = mounts.cases[+station.value];
    samples = [...current.samples, [current.degrees, 0]].sort(
      (a, b) => Math.abs(a[0]) - Math.abs(b[0]),
    );
    first = samples.findIndex((s) => s[0] === current.degrees);
  }
  configure();
  return {
    includes,
    omit: (id) => !includes(id),
    configure,
    get height() {
      return height;
    },
    get initial() {
      return first;
    },
    get max() {
      return samples.length - 1;
    },
    get stops() {
      return [0, first, samples.length - 1];
    },
    register(id, o, shell) {
      objects.push({
        id,
        o,
        shell,
        base: o.position.clone(),
        rot: o.quaternion.clone(),
      });
    },
    position(i, wide, refit) {
      const [angle, gap] = samples[i],
        slot = +station.value;
      const origin = mm(current.origin),
        axis = mm(current.axis).normalize(),
        point = mm(current.point);
      const rotation = new Quaternion().setFromAxisAngle(
        axis,
        (angle * Math.PI) / 180,
      );
      for (const { id, o, shell, base, rot } of objects) {
        const primary = id === current.moving || id === current.fixed;
        const part = id.startsWith("fit.");
        o.visible =
          primary ||
          (wide &&
            (slot < 2
              ? part
              : current.allPairs.some((pair) => pair.includes(id))));
        if (!o.visible) continue;
        o.material = !primary ? shell : id === current.moving ? moving : fixed;
        o.position.copy(base);
        o.quaternion.copy(rot);
        if (
          id === current.moving ||
          /^(ez\.|fit\.centre\.(isolator|cast|tapered))/.test(id)
        ) {
          o.position.sub(origin).applyQuaternion(rotation).add(origin);
          o.quaternion.premultiply(rotation);
        }
      }
      outline.visible = dot.visible = i >= first;
      outline.position.copy(point);
      dot.position.copy(point);
      say(
        ui,
        "phase",
        labels[slot] +
          " · " +
          (angle > 0 ? "+" : "") +
          angle.toFixed(i === first ? 4 : 1) +
          "°",
      );
      say(
        ui,
        "gap",
        i < first
          ? gap.toFixed(3) + " mm modeled gap"
          : i === first
            ? "First contact · red marker"
            : "Surfaces cross · marker at first contact",
      );
      say(
        ui,
        "limit",
        "Orange moves · Blue fixed · Assumed axis, unmeasured travel",
      );
      const dir = [
        [0.34, -0.44, 1],
        [-0.34, -0.44, 1],
        [-0.85, 1, 0.44],
        [0.21, 0.43, -1],
      ][slot];
      height = wide ? (slot < 2 ? 2.93 : 3.1) : slot < 2 ? 0.97 : 1.14;
      if (refit)
        camera(
          frame,
          wide && slot < 2 ? mm([0, -621, 410]) : point,
          height,
          dir,
        );
    },
  };
}

const friendly = (id) =>
  id
    .replace(/^(h6|ez|structure|ref|running)\./, "")
    .replace(/^centre\./, "")
    .replaceAll(".", " ");
const stopList = (values, max) =>
  [...new Set([0, ...values, max])]
    .filter((i) => i >= 0 && i <= max)
    .sort((a, b) => a - b);
export function driveStudy({ mm, crank, frame, ui, stage, cleanup }) {
  const names = path.rows.map(
    (r) =>
      "EX-02573 · " +
      r.number +
      " · " +
      r.bank +
      (Math.abs(r.center[0]) > 254 ? " outboard" : " inboard"),
  );
  names.push("8 · RH · Filter omitted for comparison");
  const station = picker(ui, names);
  const [setup, motion] = ui.querySelectorAll("[data-tools] select");
  station.value = "3";
  setup.value = "short";
  motion.value = "entry";
  const blue = material(cleanup, 0x5bc6ec, { flatShading: true });
  const amber = material(cleanup, 0xf4a432);
  const interference = material(cleanup, 0xf18a48, {
    transparent: true,
    opacity: 0.65,
    depthWrite: false,
  });
  const red = material(cleanup, 0xef5733, { emissive: 0x4a0b06 });
  const steel = material(cleanup, 0x9fbbc8, {
    metalness: 0.68,
    flatShading: true,
  });
  const clear = material(cleanup, 0x536d84, {
    transparent: true,
    opacity: 0.2,
    depthWrite: false,
  });
  const components = {};
  for (const [key, [v, f]] of Object.entries(tools.mesh)) {
    const g = new BufferGeometry().setFromPoints(v.map(mm));
    g.setIndex(f.flat());
    g.computeVertexNormals();
    cleanup.push(g);
    const obj = new Mesh(g, blue);
    components[key] = obj;
    stage.add(obj);
  }
  const contacts = new Set(
    tools.cases.flatMap((c) => [...c.entry, ...c.swing].map((x) => x[2])),
  );
  const includes = (id) =>
    contacts.has(id) ||
    /^h6\.(LH|RH)\.(port\.|collector|head\.flange|manifold\.gasket)/.test(id) ||
    id === "ez.centre.spin.on.filter";
  const objects = [];
  let c, row, offset, height, stops, max, initial;
  function configure() {
    const removed = +station.value === 10;
    row = path.rows[removed ? 7 : +station.value];
    c = tools.cases.find(
      (t) =>
        t.number === row.number &&
        t.filterOff === removed &&
        t.tool === setup.value,
    );
    offset =
      !removed &&
      offsets.find((t) => t.number === row.number && t.tool === setup.value);
    motion.options[1].disabled = !offset;
    if (!offset && motion.value === "offset") motion.value = "entry";
    const mode = motion.value;
    if (mode === "entry") {
      max = 240;
      initial = c.entry[0]?.[0] ?? 0;
      stops = stopList([initial, 16, 60, 120, c.entry.at(-1)?.[1]], max);
    } else if (mode === "offset") {
      max = 16 + offset.lateralSteps + 448;
      initial = 16 + offset.lateralSteps;
      stops = stopList([16, initial, 16 + offset.minimum[2]], max);
    } else {
      max = 359;
      initial = c.arc ? Math.floor((c.arc[0] + (c.arc[2] - 1) / 2) % 360) : 0;
      stops = stopList(
        [90, 180, 270, initial, ...(c.arc?.slice(0, 2) || []), c.swing[0]?.[0]],
        max,
      );
    }
  }
  configure();
  return {
    configure,
    includes,
    omit: (id) => !includes(id),
    get initial() {
      return initial;
    },
    get max() {
      return max;
    },
    get height() {
      return height;
    },
    get stops() {
      return stops;
    },
    register(id, o, shell, original) {
      objects.push({ id, o, original });
    },
    position(i, wide, refit) {
      const swing = motion.value === "swing",
        side = motion.value === "offset";
      const block = (spans, j) => spans.find(([a, b]) => j >= a && j <= b)?.[2];
      const seated = block(c.entry, 0),
        contact = side
          ? null
          : swing
            ? block(c.swing, i) || seated
            : block(c.entry, i);
      const mouth = crank.clone().add(mm(c.mouth));
      const drop = swing
        ? 0
        : side
          ? Math.min(16, i) + Math.max(0, i - 16 - offset.lateralSteps) / 2
          : i;
      const pose = mouth.clone().add(mm([0, 0, -drop]));
      if (side)
        pose.addScaledVector(
          mm(offset.offset),
          Math.min(1, Math.max(0, (i - 16) / offset.lateralSteps)),
        );
      const pivot = pose.clone().add(mm([0, 0, -c.length]));
      const long = c.tool === "long";
      for (const [key, o] of Object.entries(components)) {
        const drive = key === "handle" || key === "tang";
        o.visible = drive
          ? swing
          : key === "bar"
            ? long
            : key === (long ? "deep" : c.tool);
        o.position.copy(drive ? pivot : pose);
        o.rotation.y = key === "handle" ? (i * Math.PI) / 180 : 0;
        o.material =
          contact && (drive ? block(c.swing, i) : !swing || seated)
            ? red
            : key === "bar" || key === "tang"
              ? steel
              : blue;
      }
      for (const { id, o, original } of objects) {
        const target = id === row.nut || id === row.nut + ".flange";
        const bank = id.startsWith("h6." + row.bank + ".");
        const filter =
          id === "ez.centre.spin.on.filter" &&
          !c.filterOff &&
          row.bank === "RH";
        const context =
          bank && /port\.|collector|head\.flange|manifold\.gasket/.test(id);
        o.visible = id === contact || context || filter;
        o.material =
          id === contact
            ? interference
            : target
              ? amber
              : id === row.stud || id.endsWith("head.flange")
                ? original
                : clear;
      }
      const arc = c.arc ? c.arc[0] + "–" + c.arc[1] + "°" : "none";
      say(
        ui,
        "phase",
        swing
          ? "Ratchet · " + i + "° · Handle arc " + arc
          : side
            ? "Socket offset · " + drop.toFixed(1) + " mm out"
            : "Straight · " +
              drop +
              " mm out · " +
              c.entryBlocks +
              "/241 blocked",
      );
      say(
        ui,
        "gap",
        contact
          ? "Contact · " + friendly(contact)
          : side
            ? "Offset segment minimum " + offset.minimum[0].toFixed(2) + " mm"
            : "Clear at this sample",
      );
      say(
        ui,
        "limit",
        swing
          ? (seated
              ? "Socket blocked at seat"
              : c.entryBlocks
                ? "Straight entry blocked"
                : "Straight entry clear") + " · Handle sweep only"
          : side
            ? "Bare socket only · Under cover off"
            : "Under cover off · Handle omitted · " +
              (c.filterOff ? "Filter omitted" : "Filter installed"),
      );
      height = wide ? 5.75 : swing ? 4.75 : long ? 3.28 : 1.63;
      if (refit) {
        const sign = row.bank === "LH" ? 1 : -1;
        const center = wide
          ? mouth.clone().add(mm([0, 0, -120]))
          : swing
            ? pivot
            : pose.clone().add(mm([0, 0, -c.length / 2]));
        camera(
          frame,
          center,
          height,
          swing
            ? [0.12 * sign, -1, 0.25]
            : [
                Math.abs(row.center[0]) < 254 ? -1.2 * sign : 1.2 * sign,
                -0.32,
                0.62,
              ],
        );
      }
    },
  };
}
