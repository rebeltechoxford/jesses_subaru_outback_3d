import {
  BufferGeometry,
  Float32BufferAttribute,
  Mesh,
  MeshStandardMaterial,
  Vector3,
  RingGeometry,
  MeshBasicMaterial,
  DoubleSide,
} from "three";
import bolts from "./dist/chain-bolts.json";
import grid from "./dist/switch-grid.json";

const photo = grid.findIndex((row) => row.aft === 20 && row.height === 62);
const timing = "ez.centre.timing.cover",
  seal = "ez.centre.chain.case.seal";
const colors = { A: 0xeaa144, B: 0x61bade, C: 0x6bca95 };
const headKey = (id) => "ez.centre.cover.screw." + id + ".hex";
const side = (id) =>
  /^(ez\.centre\.(oil\.pressure\.switch|pressure\.(terminal|connector|boss))$|oil\.switch\.|p06\.e11\.(sleeve|terminal|copper)$)/.test(
    id,
  );

// Only the loose bolt uses the full nominal length. The installed proxy stops
// at the casting face. A 1 mm pitch is illustrative. No tap is implied.
function shank(length) {
  const v = [],
    idx = [],
    n = 36,
    steps = length * 10;
  const start = 2.2;
  for (let j = 0; j <= steps; j++) {
    const t = start + ((length - start) * j) / steps;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * 2 * Math.PI;
      const wave = (t - i / n + 1) % 1;
      const crest = Math.min(1, Math.max(0, 1.2 - 2.5 * Math.abs(wave - 0.5)));
      const r =
        2.47 + 0.53 * crest * Math.min(1, (length - t) * 1.5, (t - start) * 2);
      v.push(0.001 * r * Math.cos(a), 0.001 * r * Math.sin(a), -0.001 * t);
      if (j > 0) {
        const p = j * n + i,
          q = j * n + ((i + 1) % n);
        idx.push(p - n, p, q, q, q - n, p - n);
      }
    }
  }
  for (let i = 1; i < n - 1; i++) {
    const e = steps * n;
    idx.push(0, i, i + 1, e, e + i + 1, e + i);
  }
  const g = new BufferGeometry();
  g.setAttribute("position", new Float32BufferAttribute(v, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

export function coverStudy(key, { stage, cleanup, mm, crank, frame, ui }) {
  const screws = key === "cover",
    axis = key === "axis";
  const count = screws ? 39 : axis ? grid.length : 4;
  const rows = new Map(),
    threads = new Map();
  const amber = new MeshStandardMaterial({
    color: 0xffb544,
    roughness: 0.36,
    metalness: 0.43,
    emissive: 0x80410d,
  });
  const red = new MeshStandardMaterial({
    color: 0xef4637,
    roughness: 0.5,
    transparent: true,
    opacity: 0.54,
    depthWrite: false,
  });
  const ghost = new MeshStandardMaterial({
    color: 0xabc2d0,
    roughness: 0.48,
    transparent: true,
    opacity: 0.21,
    depthWrite: false,
  });
  const palette = Object.fromEntries(
    Object.entries(colors).map(([key, color]) => [
      key,
      new MeshStandardMaterial({ color, metalness: 0.32, roughness: 0.42 }),
    ]),
  );
  cleanup.push(amber, red, ghost, ...Object.values(palette));
  const allHits = new Set(
    grid.flatMap((r) => [...r.switch, ...r.plug, ...r.seated]),
  );
  const wanted = (id) =>
    screws
      ? id === timing ||
        /^(ez\.centre\.(chain\.lug\.|cover\.screw\.)|ez\.(LH|RH)\.cam\.(boss|centre)\.)/.test(
          id,
        )
      : axis
        ? side(id) ||
          allHits.has(id) ||
          /ez\.centre\.(oil\.cooler\.plate|cooler\.mount|heat\.exchanger|filter\.|spin\.on\.filter)/.test(
            id,
          )
        : id === timing || id === seal;
  const say = (name, value) =>
    (ui.querySelector("[data-" + name + "]").textContent = value);
  let marker;
  if (screws) {
    marker = new Mesh(
      new RingGeometry(0.017, 0.021, 48),
      new MeshBasicMaterial({
        color: 0xff801e,
        side: DoubleSide,
        depthTest: false,
        depthWrite: false,
      }),
    );
    marker.renderOrder = 30;
    stage.add(marker);
    cleanup.push(marker.geometry, marker.material);
  }
  let height;
  return {
    initial: axis ? photo : 0,
    max: count - 1,
    stops: Array.from({ length: count }, (_, i) => i),
    get height() {
      return height;
    },
    includes: wanted,
    omit: (id) => !wanted(id),
    register(id, o, shell, original) {
      if (id === timing) o.material = original;
      rows.set(id, { o, mat: o.material, base: o.position.clone() });
    },
    position(i, wide, refit) {
      let target, dir;
      for (const { o, mat, base } of rows.values()) {
        o.position.copy(base);
        o.material = mat;
        o.visible = true;
      }
      for (const thread of threads.values()) thread.visible = false;
      if (screws) {
        const b = bolts[i];
        const head = rows.get(headKey(b.id));
        if (!head) throw Error("Missing cover bolt " + b.number);
        const gap = wide ? 0 : 81;
        marker.visible = wide;
        marker.position.copy(crank).add(mm([b.x, -251, b.z]));
        for (const row of bolts) {
          const selected = row === b;
          const cap = rows.get(headKey(row.id)).o;
          const flange = rows.get(
            "ez.centre.cover.screw." + row.id + ".seat",
          ).o;
          if (wide) {
            cap.material = selected ? amber : palette[row.group];
            if (selected) {
              flange.material = amber;
              rows.get("ez.centre.chain.lug." + row.id).o.material = amber;
            }
          } else if (selected) {
            cap.position.add(mm([0, -gap, 0]));
            flange.position.add(mm([0, -gap, 0]));
          }
        }
        if (!wide) {
          if (!threads.has(b.length)) {
            const g = shank(b.length);
            const mesh = new Mesh(
              g,
              new MeshStandardMaterial({
                color: 0xb0a492,
                metalness: 0.74,
                roughness: 0.37,
              }),
            );
            cleanup.push(g, mesh.material);
            stage.add(mesh);
            threads.set(b.length, mesh);
          }
          const model = threads.get(b.length);
          model.visible = true;
          model.position.copy(crank).add(mm([b.x, -239.3 - gap, b.z]));
        }
        target = wide
          ? [0, -237, -47]
          : [b.x, -239.3 - gap + (b.length - 5) / 2, b.z];
        dir = wide ? [0, 0, 1] : [1, 0.22, 0.57];
        height = wide ? 4.85 : (b.length + 19) * 0.011;
        say("phase", "Cover bolt " + b.number + " / 39 · Group " + b.group);
        say(
          "gap",
          "M6 × " +
            b.length +
            " mm · " +
            (b.drive === "external" ? "External hex" : "Recessed hex"),
        );
        say(
          "limit",
          wide
            ? "A · 21 mm     B · 30 mm     C · 53 mm     •     Estimated centers"
            : "Loose bolt · Thread profile estimated · Wide locates the seat",
        );
      } else if (axis) {
        const row = grid[i];
        const delta = mm([-row.outboard, row.aft - 11, row.height - 57]);
        const clash = [...row.switch, ...row.plug];
        for (const [id, { o }] of rows) {
          if (side(id)) {
            o.position.add(delta);
            if (id.endsWith("oil.pressure.switch")) o.material = amber;
          } else if (clash.includes(id)) o.material = red;
          else if (!/filter|cooler|exchanger/.test(id)) o.material = ghost;
        }
        target = [-180, -146, -138];
        height = wide ? 3.9 : 1.94;
        dir = [-1, -0.12, 0.22];
        say(
          "phase",
          (i === 0
            ? "Installed"
            : i === 1
              ? "Previous"
              : i === photo
                ? "Photo 209"
                : "Trial " + i) +
            " · " +
            Math.abs(row.aft) +
            " mm " +
            (row.aft < 0 ? "forward" : "aft") +
            " · " +
            row.height +
            " mm up",
        );
        say(
          "gap",
          (clash.length
            ? clash.length + " switch / plug contacts"
            : "Switch and plug clear") +
            " · Socket blocked " +
            row.blocked +
            " / 161",
        );
        say(
          "limit",
          row.outboard +
            " mm outward · Feed and loom omitted · Red marks interference",
        );
      } else {
        const gap = [0, 4, 15, 40][i];
        rows.get(seal).o.position.add(mm([0, gap, 0]));
        target = wide ? [0, -181, -47] : [-271, -181 + gap / 2, -136];
        dir = wide ? [0.05, 0.12, -1] : [0.35, -1, -0.54];
        height = wide ? 4.85 : 1.13;
        say(
          "phase",
          "Chain cover · " +
            (gap ? gap + " mm separation" : "Seated perimeter"),
        );
        say("gap", "Gray silicone · 3.5 ± 0.5 mm bead before compression");
        say("limit", "Estimated 0.20 mm film · Internal bolt seals omitted");
      }
      if (refit)
        frame(
          crank.clone().add(mm(target)).multiplyScalar(10),
          wide && !axis ? 9.3 : height,
          new Vector3(...dir).normalize().multiplyScalar(78),
        );
    },
  };
}
