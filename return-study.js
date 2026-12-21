import {
  Mesh,
  MeshStandardMaterial,
  TubeGeometry,
  CurvePath,
  LineCurve3,
  Group,
} from "three";
import report from "./dist/heater-return.json";

// CO-02659. All individual parts come from the installed export.
// The blue overlay follows the same 4 mm gauge used by check_return_pipe.
export function returnStudy(panel, root, toThree, change) {
  const row = document.createElement("div");
  row.className = "ref-row frame-actions";
  row.hidden = true;
  const modes = {
    route: [
      "Route",
      "Heater return · 14165AA090",
      "Two brackets carry the black pipe from the heater hose to the thermostat seat.",
    ],
    inlet: [
      "Hose",
      "Connector · 99078AA700",
      "Both spring clamps grip the hose. The pipe and hose obstruct access to pan bolt 7.",
    ],
    front: [
      "Front",
      "Pan support",
      "The LH exhaust blocks a straight tool approach. The small gauge fits at the bolt head.",
    ],
    rear: [
      "Rear",
      "Rear support",
      "The starter obstructs a straight tool approach. Access on the car still needs checking.",
    ],
    probe: [
      "Bore",
      "Return path · 4 mm radius",
      "Blue traces a clear bore into the thermostat chamber. Flow and sealing remain unverified.",
    ],
  };
  let mode = "route";
  for (const [key, [label]] of Object.entries(modes)) {
    const b = document.createElement("button");
    b.textContent = label;
    b.dataset.returnMode = key;
    b.onclick = () => {
      mode = key;
      change();
    };
    b.style.minWidth = "0";
    b.style.paddingInline = "3px";
    row.appendChild(b);
  }
  panel.querySelector("[data-timing]").after(row);
  const trace = new Group();
  root.add(trace);
  trace.visible = false;
  const path = new CurvePath();
  const points = [
    [145, -129, -165],
    [145, -124, -165],
    ...report.hosePathMM.slice(0, -1),
    ...report.pipePathMM.slice(1),
  ].map(toThree);
  points.slice(1).forEach((p, i) => path.add(new LineCurve3(points[i], p)));
  trace.add(
    new Mesh(
      new TubeGeometry(path, 440, 0.001 * report.boreProbeMM, 16, false),
      new MeshStandardMaterial({ color: 0x009aca, roughness: 0.32 }),
    ),
  );
  const prefix = "ez.centre.heater.";
  return {
    set(v) {
      mode = Object.hasOwn(modes, v) ? v : "route";
    },
    show(active) {
      row.hidden = !active;
      trace.visible = active && mode === "probe";
      for (const b of row.children) {
        const on = b.dataset.returnMode === mode;
        b.classList.toggle("on", on);
        b.setAttribute("aria-pressed", String(on));
      }
    },
    direction() {
      return mode === "rear"
        ? "returnBack"
        : mode === "inlet"
          ? "returnElbow"
          : "returnPipe";
    },
    bounds(box) {
      const limits = {
        inlet: [
          [116, -165, -190],
          [183, -35, -122],
        ],
        front: [
          [104, 64, -181],
          [189, 121, -108],
        ],
        rear: [
          [192, 174, 14],
          [260, 238, 81],
        ],
      }[mode];
      if (limits) {
        box.makeEmpty();
        for (const point of limits)
          box.expandByPoint(root.localToWorld(toThree(point)));
      }
    },
    place({ o, base, orientation, material }, selected, tint, ghost) {
      const id = o.userData.occurrence || "";
      const seat = id === "ez.centre.thermostat.seat";
      const host =
        (mode === "front" && id === "ez.centre.upper.oil.pan") ||
        (mode === "rear" && id === "ez.LH.cylinder.head");
      o.visible = host || seat || id.startsWith(prefix);
      o.material = material;
      if (!o.visible) return;
      o.position.copy(base);
      o.quaternion.copy(orientation);
      o.material =
        host || mode === "probe"
          ? ghost(material)
          : o === selected
            ? tint(material)
            : material;
    },
    caption(d) {
      const [, title, desc] = modes[mode];
      panel.querySelector(".frame-info strong").textContent = d?.part || title;
      panel.querySelector(".frame-info span").textContent = desc;
    },
  };
}
