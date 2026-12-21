import {
  Box3,
  Vector3,
  Group,
  Mesh,
  SphereGeometry,
  MeshBasicMaterial,
} from "three";
import { Line2 } from "three/examples/jsm/lines/Line2.js";
import { LineGeometry } from "three/examples/jsm/lines/LineGeometry.js";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";
import { circuits, devices, points, wiring, ports } from "./electrical.mjs";

const local = ([x, y, z]) => new Vector3(x, z, -y).multiplyScalar(0.001);
const key = (id) => "p11.electrical." + id;
export const lid = (id) =>
  id === key("main.box.cover")
    ? "Engine fuses"
    : id === key("lh.auxiliary.relay.cover")
      ? "Fan & DRL"
      : "";
export function tracer(panel, root, select, back, refit) {
  const group = new Group(),
    ui = document.createElement("div");
  root.add(group);
  ui.style.cssText = "font-size:12px;line-height:1.45;margin-top:6px";
  ui.hidden = true;
  ui.innerHTML = `<div class="ref-row"><select style="min-width:0;flex:1" data-circuit aria-label="Electrical component"><option value="">Find fuse, relay, ECU or ground…</option></select><button data-box>Back to box</button></div>
 <div data-route><div class="ref-row"><select style="flex:1;min-width:0" data-branch aria-label="Circuit branch"></select><button data-route-fit>Fit trace</button></div>
 <div data-chain style="font-weight:600"></div><span data-detail></span> <a target="_blank" rel="noopener" style="color:#ffbd80" data-wi></a> <a target="_blank" rel="noopener" style="color:#52eaca" data-ground></a>
 <div data-legend><span style="color:#ffbf53">● Feed</span> · <span style="color:#7dcfff">● Control / signal</span> · <span style="color:#52eaca">● Return</span><br>Solid follows modeled loom · dashed spans are schematic</div></div>`;
  panel.append(ui);
  const find = (q) => ui.querySelector("[data-" + q + "]"),
    menu = find("circuit"),
    branch = find("branch");
  const sections = new Map();
  for (const [code, c] of Object.entries(circuits)) {
    if (!sections.has(c.section)) {
      const o = document.createElement("optgroup");
      o.label = c.section;
      sections.set(c.section, o);
      menu.append(o);
    }
    sections
      .get(c.section)
      .append(
        new window.Option(
          c.label + (c.amps ? " · " + c.paths[0]?.name : ""),
          code,
        ),
      );
  }
  let nodes,
    code = "",
    index = 0,
    open = "",
    suspended = false;
  const choose = (id, n = 0) => {
    if (!Object.hasOwn(circuits, id)) return;
    code = id;
    index = Number.isInteger(+n) && circuits[id].paths[+n] ? +n : 0;
    suspended = false;
    select(nodes.get(circuits[id].id));
  };
  menu.onchange = () => (menu.value ? choose(menu.value) : back(open));
  branch.onchange = () => choose(code, branch.value);
  find("box").onclick = () => {
    if (suspended && circuits[code]?.paths.length) return choose(code, index);
    const current = code,
      i = index;
    back(open);
    if (circuits[current]?.paths.length) {
      code = current;
      index = i;
      suspended = true;
      select(nodes.get(circuits[current].id));
    }
  };
  find("route-fit").onclick = refit;

  const marks = [];
  function mark(point, text, hue) {
    const el = document.createElement("span");
    el.dataset.traceLabel = "";
    el.textContent = text;
    el.style.cssText =
      "position:absolute;pointer-events:none;white-space:nowrap;font:600 11px system-ui;padding:4px 7px;border-radius:5px;color:white;background:#111d2eef;box-shadow:0 2px 6px #16213540;border-left:3px solid " +
      hue;
    marks.push({ point, el });
  }
  function labels(art, cam) {
    if (!marks.length) return;
    const canvas = art.querySelector("canvas"),
      w = canvas.clientWidth,
      h = canvas.clientHeight;
    const occupied = [];
    for (const { point, el } of marks) {
      if (!el.parentNode) art.append(el);
      const v = root.localToWorld(point.clone()).project(cam);
      const x = ((v.x + 1) * w) / 2,
        y = ((1 - v.y) * h) / 2;
      el.hidden = false;
      const width = el.offsetWidth;
      const place = [x + 10, x - width - 10].find(
        (l) =>
          l > 3 &&
          l + width < w - 3 &&
          !occupied.some(
            ([a, b, c]) =>
              l < c + 3 && l + width > a - 3 && Math.abs(b - y) < 26,
          ),
      );
      el.hidden =
        place === undefined ||
        y < 14 ||
        y > h - 14 ||
        x < 0 ||
        x > w ||
        Math.abs(v.z) > 1;
      if (el.hidden) continue;
      occupied.push([place, y, place + width]);
      el.style.left = place + "px";
      el.style.top = y - 12 + "px";
    }
  }
  function cleanLabels() {
    for (const { el } of marks.splice(0)) el.remove();
  }
  function clear() {
    cleanLabels();
    for (const obj of group.children) {
      obj.geometry.dispose();
      obj.material.dispose();
    }
    group.clear();
  }
  function draw(path, selected) {
    const visible = new Set([selected]);
    const signal = path.type === "Signal";
    const add = (id) => {
      const m = nodes.get(id);
      if (!m) throw Error("Missing electrical occurrence " + id);
      visible.add(m);
      return m;
    };
    const center = (m) =>
      root.worldToLocal(new Box3().setFromObject(m).getCenter(new Vector3()));
    if (!signal)
      for (const m of nodes.values())
        if (
          m.userData.system === "Electrical" &&
          m.userData.section === "Battery"
        )
          visible.add(m);

    let color = signal || path.type === "Control" ? 0x50bcff : 0xffad18;
    function dot(point) {
      const m = new Mesh(
        new SphereGeometry(0.009, 12, 8),
        new MeshBasicMaterial({
          color,
          depthTest: false,
          depthWrite: false,
          toneMapped: false,
        }),
      );
      m.position.copy(point);
      m.renderOrder = 902;
      group.add(m);
    }
    function line(ps, dashed) {
      const geo = new LineGeometry();
      geo.setPositions(ps.flatMap((p) => p.toArray()));
      const mat = new LineMaterial({
        color,
        linewidth: dashed ? 2.6 : 4,
        dashed,
        dashSize: 0.035,
        gapSize: 0.025,
        depthTest: false,
        depthWrite: false,
        toneMapped: false,
      });
      const obj = new Line2(geo, mat);
      obj.computeLineDistances();
      obj.renderOrder = dashed ? 900 : 901;
      group.add(obj);
    }
    let last = center(
      add(signal ? circuits[path.steps[0]].id : key("positive.post")),
    );
    dot(last);
    const origin = last;
    mark(center(selected), circuits[code].label.split(" · ")[0], "#ffad43");
    function jump(to) {
      if (last.distanceTo(to) > 0.0001) line([last, to], true);
      last = to;
    }
    function step(token) {
      const [id, start, end] = token.replace(/^-/, "").split(":");
      if (id === "drl" && path.steps.some(s => s.startsWith("-beam"))) color = 0x0ce6bb;
      const p = points[id];
      if (circuits[id]) {
        jump(center(add(circuits[id].id)));
        dot(last);
        if (/^B13/.test(id)) add(key("rh.ecm"));
      } else if (Array.isArray(p)) {
        jump(local(p));
        dot(last);
      } else {
        const wire = add(
          nodes.has(key(p)) ? key(p) : nodes.has("p11.wiring." + p)
            ? "p11.wiring." + p
            : "p11.lighting." + p,
        );
        const {wireMM,wireStops} = wire.userData;
        const first = start === undefined ? 0 : wireStops[+start];
        const final = end === undefined ? wireMM.length-1 : wireStops[+end];
        if (!(first < final)) throw Error("Invalid wire section " + token);
        const ps = wireMM
          .slice(first, final + 1)
          .map(local);
        if (token.startsWith("-")) ps.reverse();
        jump(ps[0]);
        line(ps, false);
        last = ps.at(-1);
      }
    }
    if (!signal && path.type !== "Motor") step("link");
    const alternate=path.panel?.refs.find(ref=>ports[ref[0]]===code);
    const route=path.steps.slice();
    if(alternate){
      const i=route.indexOf(path.panel.f);
      route.splice(i+1,2,code,"fb"+alternate[0]);
    }
    route.forEach(step);
    if (path.steps.includes("motor")) {
      add(key("starter.motor.yoke"));
      add(key("starter.solenoid"));
    }
    if (path.steps.includes("pumpLine")) {
      add("p08.fuel.pump.electrical.connection");
      add("p08.fuel.pump.motor.lead.0");
      add("p08.fuel.pump.motor.lead.1");
      jump(center(add("p08.fuel.fuel.pump.motor")));
      add("p08.fuel.pump.pickup.strainer");
    }
    if (path.steps.includes("egr") || path.steps.includes("-egr"))
      add("p08.emissions.egr.valve");
    if (path.steps.includes("-purge"))
      add("p08.emissions.purge.control.solenoid.valve");
    for (const side of ["L", "R"])
      for (const [token, part] of [
        ["dip", "dip"],
        ["beam", "main"],
      ]) {
        if (path.steps.includes("-" + token + side))
          add(
            "p11.lighting." + side.toLowerCase() + "h." + part + ".lamp.holder",
          );
      }
    for (const [token,prefix] of [["B8","front.motor."],["D43","hatch.motor."],["B146","b146.pump."],["B147","b147.pump."],["B396","washer.level."]])
      if (path.steps.includes(token)) for (const [id,m] of nodes) if (id.startsWith(key(prefix)))visible.add(m);
    if (path.steps.at(-1) !== code)
      mark(
        last,
        path.name.split(" · ")[0],
        signal || path.type === "Control" ? "#7dcfff" : "#ffbf53",
      );
    if (!signal) mark(origin, "12 V", "#52eaca");
    dot(last);
    color = 0x0ce6bb;
    // Chassis is a shared return. This dashed span isn't a dedicated cable.
    if (!signal) {
      if (
        path.type === "Motor" ||
        path.steps.includes("-starter") ||
        path.steps.includes("-alt")
      )
        step("-strap");
      if (path.steps.includes("B146")||path.steps.includes("B147"))
        ["wash"+(path.steps.includes("B146")?"F":"R"),"trunk","dash:5:8","stalk","B70"].forEach(step);
      if (path.ground) {
        const {junction,pin,steps} = path.ground;
        steps.forEach(step);
        step(junction);
        add("p11.wiring." + junction.toLowerCase() + ".terminals");
        if (code !== junction) mark(last, junction + " / " + pin, "#52eaca");
      }
      step("-earth");
      jump(center(add(key("negative.post"))));
      dot(last);
    }
    for (const m of nodes.values()) m.visible = visible.has(m);
  }
  function sync(selected, system, section) {
    const id = selected?.userData.occurrence,
      next = devices[id] || "",
      c = circuits[next];
    if (next !== code) {
      code = next;
      index = 0;
      suspended = false;
    }
    clear();
    open = c?.section || lid(id) || section;
    ui.hidden = !c && !lid(id) && system !== "Electrical";
    menu.value = code;
    find("box").hidden = !c && !lid(id);
    find("box").textContent = lid(id)
      ? "Open box"
      : open === "ECU"
        ? "Back to ECU"
        : open === "Starter"
          ? "Locate stud"
          : /^B4/.test(open) ? "Locate junction" : /wiper|washer/i.test(open) ? "Locate part" : "Back to box";
    if (suspended && c?.paths.length) find("box").textContent = "Trace circuit";
    find("route").hidden = !c || suspended;
    if (!c) return false;
    const p = c.paths[index];
    branch.replaceChildren(
      ...c.paths.map(
        (path, i) =>
          new window.Option(
            i +
              1 +
              "/" +
              c.paths.length +
              " · " +
              path.type +
              " · " +
              path.name,
            i,
          ),
      ),
    );
    branch.value = String(index);
    branch.hidden = find("route-fit").hidden = find("legend").hidden = !p;
    const g = p?.ground, ref = find("ground");
    ref.hidden = !g;
    if (g) {
      ref.href = wiring + "#page=" + (g.page - 2);
      ref.textContent = "WI-" + g.page + " ↗";
    }
    const panelNote = p?.panel ? "F/B " + p.panel.entry + " → " + p.panel.refs.join(", ") : "";
    find("detail").textContent = [p?.note || c.status, panelNote, g?.note].filter(Boolean).join(" · ");
    const wi = find("wi"),
      page = p?.page || c.page;
    wi.href = wiring + "#page=" + (page - 2);
    wi.textContent = "WI-" + page + " ↗";
    const stops =
      p?.steps.map((x,i)=>p.panel && p.steps[i-1]===p.panel.f && p.panel.refs.some(ref=>ports[ref[0]]===code)?code:x)
        .filter((x) => circuits[x])
        .map((x) => circuits[x].label.split(" · ")[0]) || [];
    find("chain").textContent = !p
      ? ""
      : p.type === "Signal"
        ? [...stops, p.name].join(" → ")
        : ["B+", ...stops, p.name, g ? g.junction + " / " + g.pin : "Ground", "B−"].join(" → ");
    if (!p || suspended) return false;
    draw(p, selected);
    return true;
  }
  return {
    sync,
    choose,
    group,
    labels,
    cleanLabels,
    attach(ms) {
      nodes = new Map(ms.map((m) => [m.userData.occurrence, m]));
    },
    resume() {
      suspended = false;
    },
    suspend() {
      suspended = true;
    },
    get active() {
      return !!group.children.length;
    },
    direction(system, section) {
      if (group.children.length) return new Vector3(0.28, 1, 0.24);
      if (system !== "Electrical") return;
      if (section === "Fuse support" || /^B4/.test(section)) return new Vector3(.04, 1, .45);
      if (section === "Front wipers") return new Vector3(0.02, .97, .7);
      if (section === "Rear wiper") return new Vector3(0, .83, -.9);
      if (section === "Wiper controls") return new Vector3(0.16, .7, -.9);
      if (section === "Engine bay") return new Vector3(0, 0.9, 0.75);
      if (section === "Battery and fuses") return new Vector3(0.12, 1, 0.39);
      if (section === "Battery") return new Vector3(0.12, 1, 0.54);
      if (["Engine fuses", "Fan & DRL"].includes(section))
        return new Vector3(0, 1, 0.22);
      if (
        section === "Cabin fuses" ||
        section === "ECU" ||
        section.includes("relays") ||
        section === "Start & reverse"
      )
        return new Vector3(0.03, 0.09, -1);
    },
  };
}
