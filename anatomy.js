import { Group, Box3, Vector3, Plane, DoubleSide } from "three";
import { wiperControls } from "./wipers.mjs";
import { serviceFinish,underHood } from "./bay-finish.js";
import { tracer,lid } from "./electrical-trace.mjs";
import { identify,sectionFor } from "./electrical.mjs";
import { coolerLines } from "./atf-study.js";
import { reviewModes } from "./tool-review.js";
import { accessStudy } from "./oil-access.js";
import { loadAnatomy } from "./anatomy-parts.js";

const eye = (on) =>
  '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3"/>' +
  (on ? "" : '<path d="M3 3L21 21"/>') +
  "</svg>";
export function anatomyStudy({ scene, frame, side, draw, cam, floorShadow }) {
  const nav = document.createElement("button"),
    menu = document.createElement("div"),
    panel = document.createElement("div"),
    root = new Group();
  nav.innerHTML = "<span>◎</span>Full model";
  nav.className = "anatomy-home";
  menu.className = "anatomy-tree";
  menu.hidden = true;
  side.prepend(nav, menu);
  menu.innerHTML = `<input placeholder="Find a part…" type="search" aria-label="Find a part">
 <div class="at-hits"></div><div class="at-layers"></div>`;
  panel.className = "brake-panel anatomy-panel";
  panel.innerHTML = `<div class="ref-title"><strong aria-live="polite"></strong><button data-all>Show hidden</button></div>
 <div class="at-note"></div><div data-powertrain hidden><a href="?layer=headsHot#engine-timing">Head outlets ↗</a> · <a href="?layer=heater#engine-timing">Heater return ↗</a> · <a href="?detail=drive&amp;unit=release#engine">Belt service ↗</a> · <a href="?detail=drive&amp;unit=alternator#engine">Alternator ↗</a> · <a href="?detail=drive&amp;unit=compressor#engine">A/C compressor ↗</a> · <a data-crank-link href="#engine-crank">Inspect crank &amp; pistons ↗</a> · <a data-timing-link href="#engine-timing">Chains &amp; oil pump ↗</a> · <a href="#engine-valves">Valves &amp; AVCS ↗</a> · <a href="#engine-passages">Block passages ↗</a> · <a href="#engine-oil">Oil system ↗</a> · <a href="?access=filter#anatomy" data-extract>Cover, filter &amp; switch ↗</a> · <a href="?system=Power%20steering&section=Pump#anatomy">Steering pump ↗</a> · <a href="?system=5-speed%20automatic&section=ATF#anatomy">ATF cooler ↗</a></div>
 <div class="ref-row"><button data-focus>Focus</button><button data-only>Isolate</button><button data-hide>Hide</button><button data-slice>Slice</button><button data-reset>Reset</button></div>
 <div data-cut hidden><div class="ref-row"><select aria-label="Slice axis"><option value="x">Across</option><option value="z">Length</option><option value="y">Height</option></select>
 <input type="range" aria-label="Slice depth" min="1" max="99" value="50"><button data-flip>Flip</button><button data-clear>Clear</button></div></div>`;
  const study = document.createElement("div");
  study.className = "ref-row frame-actions";
  study.innerHTML =
    '<select style="flex:1;min-width:0" aria-label="Assembly section" data-section></select><label data-rotors style="font-size:12px">Fan angle <input aria-label="Fan angle" style="width:74px;vertical-align:middle" type="range" min="0" max="360" value="0"></label><a style="color:#ffb473;font-size:12px" data-evidence>Evidence</a>';
  const advance = document.createElement("button");
  advance.textContent = "Next ›";
  advance.dataset.advance = "";
  advance.setAttribute("aria-label", "Next assembly section");
  advance.onclick = () =>
    showGroup(
      activeGroup,
      section.options[(section.selectedIndex + 1) % section.options.length]
        .value,
    );
  study.append(advance);
  panel.append(study);
  study.hidden = true;
  const section = study.querySelector("select");
  const atf = coolerLines(panel,root,draw,(view)=>showGroup("5-speed automatic","ATF",view));
  section.onchange = () => showGroup(activeGroup, section.value);
  study.querySelector("input").oninput = (e) => {
    const axis = new Vector3(0, 0, -1),
      r = (Number(e.target.value) * Math.PI) / 180;
    const cooling = groups.get("Cooling") || [],
      pivots = new Map();
    for (const m of cooling) {
      if (!m.userData.occurrence.endsWith(".hub")) continue;
      m.geometry.computeBoundingBox();
      pivots.set(
        m.userData.channel,
        m.geometry.boundingBox.getCenter(new Vector3()),
      );
    }
    for (const m of cooling) {
      const match = m.userData.occurrence.match(
        /^p07\.(LH|RH)\.(blade\.|hub$|nut$|rotor$)/,
      );
      if (!match) continue;
      const center = pivots.get(match[1]);
      m.position.copy(center).negate().applyAxisAngle(axis, r).add(center);
      m.quaternion.setFromAxisAngle(axis, r);
    }
    draw();
  };
  const $ = (q) => panel.querySelector(q),
    search = menu.querySelector("input"),
    layers = menu.querySelector(".at-layers"),
    hits = menu.querySelector(".at-hits");
  let ready,
    parts = [],
    selected = null,
    activeGroup = "",
    span = 26,
    shadow,
    contact,
    cut = null;
  const groups = new Map(),
    original = new Map(),
    hidden = new Set(),
    rows = new Map(),
    custom = new Map(),
    cuts = new Map();
  root.visible = false;
  root.scale.setScalar(10);
  scene.add(root);
  const trace=tracer(panel,root,m=>{
    access.close();mobileClose();
    hidden.delete(m);
    setSelected(m);cut=cuts.get(m)||null;
    sync(true,true);
  },sub=>showGroup("Electrical",sub),()=>{fit(undefined,true);draw()});
  const wipe=wiperControls(panel,draw);
  const finish=serviceFinish(panel,()=>sync());
  const group = () => (activeGroup ? groups.get(activeGroup) : parts);
  function setSelected(m) {
    const old = selected;
    selected = m;
    if (old) style(old);
    if (m) style(m);
  }
  // Share one clipped material per original finish and plane, even for a full vehicle slice.
  function style(m) {
    const clip = cuts.get(m),
      src = original.get(m),
      prior = custom.get(m);
    if (prior && --prior.refs === 0) {
      prior.mat.dispose();
      prior.cache?.delete(src);
    }
    custom.delete(m);
    let entry;
    if (m === selected) {
      const mat = src.clone();
      mat.emissive?.setHex(0xff710b);
      mat.emissiveIntensity = 1.18;
      mat.color.setHex(0xffb468);
      mat.opacity = 1;
      mat.transparent = false;
      mat.depthWrite = true;
      entry = { mat, refs: 0 };
    } else if (clip) {
      entry = clip.cache.get(src);
      if (!entry) {
        entry = { mat: src.clone(), cache: clip.cache, refs: 0 };
        clip.cache.set(src, entry);
      }
    }
    if (!entry) {
      m.material = src;
      return;
    }
    if (clip && !entry.refs) {
      entry.mat.side = DoubleSide;
      entry.mat.clippingPlanes = [clip.plane];
    }
    entry.refs++;
    custom.set(m, entry);
    m.material = entry.mat;
  }
  function fit(list = parts.filter((m) => m.visible), initial = false) {
    if (!list.length) return;
    if(trace.active && list.length>1)list=[...list,trace.group];
    if (atf.closeup && list.length>1) {
      span=.94;
      frame(new Vector3(3.85,4.56,4.63),1.1,new Vector3(0,0,-78));
      return;
    }
    const box = new Box3();
    for (const m of list) box.expandByObject(m);
    const point = box.getCenter(new Vector3());
    const bladeView = activeGroup==="Electrical" && section.value.endsWith(" blade");
    const dir = initial
      ? ((bladeView && new Vector3(.46,-.12,section.value==='Rear blade'?-1:1)) || trace.direction(activeGroup,section.value) || atf.direction || new Vector3(1, 0.45, 0.83)).normalize()
      : cam.getWorldDirection(new Vector3()).negate();
    const right = new Vector3().crossVectors(dir, cam.up).normalize(),
      up = new Vector3().crossVectors(right, dir);
    let w = 0,
      h = 0;
    for (const m of list) {
      const b = new Box3().setFromObject(m),
        c = b.getCenter(new Vector3()).sub(point),
        s = b.getSize(new Vector3());
      const extent = (v) =>
        2 * Math.abs(c.dot(v)) +
        Math.abs(v.x) * s.x +
        Math.abs(v.y) * s.y +
        Math.abs(v.z) * s.z;
      w = Math.max(w, extent(right));
      h = Math.max(h, extent(up));
    }
    span = Math.max(0.12, h * 1.19);
    frame(point, Math.max(0.16, w * 1.23), dir.multiplyScalar(78));
  }
  function sync(refit = false, initial = false) {
    finish.clear();
    if (atf.active && (activeGroup!=="5-speed automatic" || section.value!=="ATF")) atf.reset();
    for (const m of parts) m.visible = !hidden.has(m);
    if (selected && !selected.visible) setSelected(null);
    shadow.visible = contact.visible = !hidden.size && !cuts.size;
    const shown = parts.length - hidden.size,
      caption = selected?.userData.label || activeGroup || "Full model";
    $("strong").textContent = caption;
    const group = groups.get(activeGroup) || [];
    const sender = selected
      ? selected.userData.occurrence.startsWith("p06.e11.")
      : section.value === "Oil pressure switch" ||
        (activeGroup === "Wiring" && !section.value);
    const phase = sender
      ? "06"
      : selected?.userData.phase ||
        (activeGroup === "Engine" && section.value !== "Power steering"
          ? null
          : group.find((m) => m.userData.phase)?.userData.phase);
    const engineSections = activeGroup === "Engine" && !selected;
    study.hidden = !phase && !engineSections;
    if (!study.hidden) {
      const info = study.querySelector("a");
      info.hidden = !phase;
      info.href = sender
        ? "./systems/sender06.html"
        : "./systems/phase" + phase + ".html";
      info.textContent = "Phase " + phase + " · Evidence";
      study.querySelector("label").hidden =
        activeGroup !== "Cooling" || !["", "fans"].includes(section.value);
      section.hidden = section.options.length < 2 || !activeGroup;
      advance.hidden = section.hidden || activeGroup === "Cooling";
      advance.textContent =
        section.selectedIndex === section.options.length - 1 ? "All" : "Next ›";
    }
    $("[data-powertrain]").hidden =
      (selected?.userData.system || activeGroup) !== "Engine";
    $(".at-note").textContent = selected
      ? selected.userData.system +
        " · " +
        original.get(selected).name.replace(/^.*? \/ /, "") +
        (selected.userData.catalogue
          ? " · " + selected.userData.catalogue
          : "") +
        (cuts.has(selected) ? " · Sliced" : "")
      : shown
        ? shown.toLocaleString() +
          " parts visible · Tap a part or choose a system" +
          (cuts.size ? " · " + cuts.size + " sliced" : "")
        : "All parts hidden";
    if(!selected && activeGroup==="Electrical" && section.value==="Engine bay"){
      $("strong").textContent="Engine bay · Preview";
      $(".at-note").textContent="Underhood assemblies · Mounts and routing estimated";
    }
    if(selected?.userData.section==="Fuse support" || (!selected && activeGroup==="Electrical" && section.value==="Fuse support"))
      $(".at-note").textContent="LH body lead · Visible to the edge of the fuse box. Circuit unconfirmed.";
    const note=atf.sync(cuts.size>0);
    if(note){
      const evidence=study.querySelector("a");
      evidence.href="./atf-fit.json";
      evidence.textContent="Fit checks";
      evidence.hidden=false;
      if(!selected){
        $("strong").textContent="ATF cooler · Preview";
        $(".at-note").textContent=note;
      }
    }
    $("[data-all]").hidden = !hidden.size;
    $("[data-all]").textContent = "Show hidden (" + hidden.size + ")";
    $("[data-only]").disabled = !selected && !activeGroup;
    $("[data-focus]").disabled = !shown;
    $("[data-hide]").disabled = !selected && !activeGroup;
    $("[data-slice]").disabled = !shown;
    $("[data-slice]").classList.toggle("on", !!cut);
    $("[data-cut]").hidden = !cut;
    if (cut) {
      $("select").value = cut.axis;
      $("input").value = cut.depth;
      $("[data-flip]").classList.toggle("on", cut.sign === -1);
    }
    const tracing=trace.sync(selected,activeGroup,section.value);
    if(tracing){
      shadow.visible=contact.visible=false;
      study.hidden=true;
      $("[data-all]").hidden=true;
      $(".at-note").textContent="Circuit preview · "+identify(selected.userData.occurrence).section;
    }
    const electrical=!tracing&&activeGroup==="Electrical"?section.value:"";
    wipe(electrical,parts);
    if(!selected && electrical.endsWith(" blade")){
      const length={"Driver blade":650,"Passenger blade":475,"Rear blade":350}[electrical];
      $(".at-note").textContent=length+" mm · "+(length===350?"Rear frame":"Hybrid profile")+" · Estimated geometry";
    }
    if(!selected && ["Front wipers","Rear wiper","Cabin fuses","Washer system","Wiper controls"].includes(electrical)){
      $(".at-note").textContent=({
        "Front wipers":"650 / 475 mm · Drag to turn the crank · Sweep estimated",
        "Rear wiper":"350 mm · Estimated hatch sweep",
        "Cabin fuses":"Driver’s lower dash · Tap a fuse for its circuit · WI-16",
        "Washer system":"4.5 L nominal · B146 front · B147 rear · B396 level",
        "Wiper controls":"B70 · Tap the connector for switch circuits"
      })[electrical];
    }
    finish.show(!tracing&&activeGroup==="Electrical"?section.value:"",parts,original);
    for (const [k, { button, toggle }] of rows) {
      const visible = groups.get(k).filter((m) => m.visible).length;
      button.classList.toggle(
        "active",
        k === (selected?.userData.system || activeGroup),
      );
      toggle.innerHTML = eye(visible);
      toggle.title = (visible ? "Hide " : "Show ") + k;
      toggle.setAttribute("aria-label", toggle.title);
      toggle.classList.toggle("off", !visible);
    }
    if (search.value) results();
    if (refit||tracing)
      fit(
        parts.filter((m) => m.visible),
        initial||tracing,
      );
    draw();
  }
  function mobileClose() {
    side.classList.remove("show");
  }
  const access = accessStudy({
    cam,
    panel,
    root,
    draw,
    frame,
    finish: () => showGroup("Engine"),
  });
  function inspectAccess(key) {
    reset();
    shadow.visible = contact.visible = false;
    access.open(key, parts);
  }
  $("[data-extract]").onclick = (e) => {
    e.preventDefault();
    inspectAccess("filter");
  };
  function showGroup(name, sub = "", view = "route") {
    access.close();
    if(atf.active || (name==="5-speed automatic" && sub==="ATF")){
      for(const m of [...cuts.keys()]){
        cuts.delete(m);
        style(m);
      }
      atf.reset();
    }
    const members = new Set(groups.get(name) || []);
    const sectionOf = (m) =>
      m.userData.system === name
        ? m.userData.section
        : m.userData.sharedSection;
    const sections = new Set([...members].map(sectionOf).filter(Boolean));
    if(name==="Electrical"){sections.add("Battery and fuses");sections.add("Engine bay");for(const m of members)if(m.userData.blade)sections.add(m.userData.blade);}
    section.replaceChildren(new window.Option("All sections", ""));
    const order =
      name === "Power steering"
        ? ["Pump", "Reservoir", "Lines", "Rack", "Tie rods", "Column"]
        : [];
    for (const s of [...sections].sort(
      order.length ? (a, b) => order.indexOf(a) - order.indexOf(b) : undefined,
    ))
      section.add(
        new window.Option(
          name === "Electrical" && s === "Battery"
            ? "Battery · Duralast 26-DL"
            : s[0].toUpperCase() + s.slice(1),
          s,
        ),
      );
    section.value = sections.has(sub) ? sub : "";
    activeGroup = name;
    setSelected(null);
    cut = null;
    hidden.clear();
    if(name==="5-speed automatic" && section.value==="ATF"){
      const list=new Set(atf.begin(parts,view));
      for(const m of parts) if(!list.has(m)) hidden.add(m);
    } else if(name==="Electrical" && section.value==="Engine bay"){
      for(const m of parts)if(!underHood(m))hidden.add(m);
    } else if(name==="Electrical" && section.value==="Battery and fuses"){
      for(const m of parts){
        const {system,occurrence:id,section:s}=m.userData;
        if(system==="Electrical"&&["Battery","Engine fuses","Fan & DRL","Fuse support"].includes(s)&&!lid(id))continue;
        if(["p11.wiring.battery.link","p11.wiring.battery.earth","p11.wiring.earth.lug.0","p11.wiring.earth.bolt.0"].includes(id))continue;
        hidden.add(m);
      }
    } else if (name)
      for (const m of parts)
        if (
          !members.has(m) || (name==="Electrical"&&section.value&&lid(m.userData.occurrence)) ||
          (section.value && sectionOf(m) !== section.value && m.userData.blade !== section.value)
        )
          hidden.add(m);
    if(name==="Electrical"){
      if(section.value==="Cabin harness")for(const m of parts)
        if(m.userData.section==="Cabin fuses"||m.userData.occurrence==="p11.wiring.cabin.distribution")hidden.delete(m);
      const extra={"Front wipers":["ref.windshield","ref.cowl"],"Rear wiper":["ref.hatch.glass"],
        "Cabin fuses":["p11.electrical.cabin.ignition.two.relay","p11.electrical.cabin.accessory.relay"]}[section.value];
      if(extra)for(const m of parts)if(extra.includes(m.userData.occurrence))hidden.delete(m);
    }
    search.value = "";
    results();
    mobileClose();
    sync(true, true);
  }
  function toggleGroup(name) {
    access.close();
    const list = groups.get(name),
      hide = list.some((m) => m.visible);
    for (const m of list) hide ? hidden.add(m) : hidden.delete(m);
    activeGroup = "";
    cut = null;
    sync(true);
  }
  function results() {
    const q = search.value.trim().toLowerCase().split(/\s+/);
    hits.replaceChildren();
    if (!q[0]) return;
    const found = parts.filter((m) => q.every((x) => m.searchText.includes(x)));
    const header = document.createElement("small");
    header.textContent = found.length
      ? found.length + " matches" + (found.length > 40 ? " · first 40" : "")
      : "No matching parts";
    hits.append(header);
    for (const m of found.slice(0, 40)) {
      const row = document.createElement("div"),
        b = document.createElement("button"),
        t = document.createElement("button");
      b.textContent = m.userData.label;
      b.title = m.userData.system;
      b.classList.toggle("active", m === selected);
      b.onclick = () => {
        access.close();
        mobileClose();
        activeGroup = "";
        hidden.delete(m);
        trace.resume();
        setSelected(m);
        cut = cuts.get(m) || null;
        sync();
        if(!trace.active)fit([m]);
      };
      t.innerHTML = eye(!hidden.has(m));
      t.title = (hidden.has(m) ? "Show " : "Hide ") + m.userData.label;
      t.setAttribute("aria-label", t.title);
      t.onclick = () => {
        access.close();
        hidden.has(m) ? hidden.delete(m) : hidden.add(m);
        cut = null;
        sync();
      };
      row.append(b, t);
      hits.append(row);
    }
  }
  search.oninput = results;
  function plane() {
    cut.axis = $("select").value;
    cut.depth = +$("input").value;
    const { axis, sign, depth, box, plane } = cut;
    plane.normal.set(0, 0, 0);
    plane.normal[axis] = sign;
    plane.constant =
      -sign * (box.min[axis] + ((box.max[axis] - box.min[axis]) * depth) / 100);
    draw();
  }
  $("select").onchange = $("input").oninput = plane;
  $("[data-flip]").onclick = () => {
    cut.sign *= -1;
    plane();
    sync();
  };
  function clearSlice() {
    if (!cut) return;
    for (const m of cut.list)
      if (cuts.get(m) === cut) {
        cuts.delete(m);
        style(m);
      }
    cut = null;
  }
  $("[data-clear]").onclick = () => {
    clearSlice();
    sync();
  };
  $("[data-slice]").onclick = () => {
    if (cut) {
      clearSlice();
      sync();
      return;
    }
    const list = selected ? [selected] : parts.filter((m) => m.visible);
    const box = new Box3();
    for (const m of list) box.expandByObject(m);
    cut = {
      list,
      box,
      cache: new Map(),
      plane: new Plane(),
      axis: "x",
      depth: 50,
      sign: 1,
    };
    $("select").value = "x";
    $("input").value = 50;
    for (const m of list) {
      cuts.set(m, cut);
      style(m);
    }
    plane();
    sync();
  };
  $("[data-hide]").onclick = () => {
    for (const m of selected ? [selected] : group()) hidden.add(m);
    activeGroup = "";
    setSelected(null);
    cut = null;
    sync();
  };
  $("[data-all]").onclick = () => {
    trace.suspend();
    hidden.clear();
    activeGroup = "";
    sync(true);
  };
  $("[data-only]").onclick = () => {
    if (!selected) return showGroup(activeGroup, section.value);
    trace.suspend();
    for (const m of parts) if (m !== selected) hidden.add(m);
    sync(true);
  };
  $("[data-focus]").onclick = () =>
    fit(selected ? [selected] : parts.filter((m) => m.visible));
  function reset() {
    for (const m of [...cuts.keys()]) {
      cuts.delete(m);
      style(m);
    }
    const angle = study.querySelector("input");
    if (angle.value !== "0") {
      angle.value = 0;
      angle.dispatchEvent(new Event("input"));
    }
    showGroup("");
  }
  $("[data-reset]").onclick = reset;
  return {
    nav,
    panel,
    labels:art=>trace.labels(art,cam),
    fit: () => {
      if (!access.active) fit();
    },
    get verticalSpan() {
      return access.active ? access.height : span;
    },
    load() {
      return (ready ??= loadAnatomy()
        .then((ms) => {
          parts = ms;
          trace.attach(ms);
          for (const m of parts) {
            const d = m.userData;
            const device=identify(d.occurrence);
            if(/^B4(78|79|83)$/.test(device?.section))d.system="Electrical";
            if(d.system==="Electrical"){
              d.section=sectionFor(d.occurrence)||d.section;
              if(d.drawing==="Owner 1–2 · LH fuse support")d.section="Fuse support";
              if(device)d.label=device.label;
              if(d.occurrence.endsWith(".fb.loom")) d.section="Cabin harness";
            }
            original.set(m, m.material);
            m.searchText = [d.system, d.label, d.occurrence, d.catalogue,device?.paths.map(p=>p.name).join(" ")]
              .join(" ")
              .toLowerCase();
            if (!groups.has(d.system)) groups.set(d.system, []);
            groups.get(d.system).push(m);
            root.add(m);
          }
          // Share the installed occurrences with functional subsystems.
          // No scene clones or duplicate picks. Keep the owning system first.
          for (const m of parts) {
            const d = m.userData,
              id = d.occurrence;
            const share = (name, section) => {
              if (groups.has(name)) {
                d.sharedSection = section;
                groups.get(name).push(m);
              }
            };
            if (/^ez\.(LH|RH)\.(fuel\.rail|injector\.)/.test(id))
              share("Fuel delivery", "Injection");
            if (d.system === "Fuel tank") share("Fuel delivery", "Tank");
            if (/^ez\.centre\.(compressor|ac)\./.test(id))
              share("HVAC", "refrigeration");
            if (
              d.system === "Cooling" &&
              ["heater", "fans"].includes(d.section)
            )
              share("HVAC", d.section);
            if (/^B4(78|79|83)$/.test(d.section)) share("Wiring", d.section);
            if (id.startsWith("p11.Structure."))
              share("Fuel delivery", "Access covers");
            if (id.startsWith("p06.e11.")) {
              share("Engine", d.section);
              share("Electrical", d.section);
            }
            if (id.startsWith("ez.centre.generator."))
              share("Electrical", "Generator");
          }
          for (const m of parts) {
            const d = m.userData,
              id = d.occurrence;
            if (
              /^ez\.centre\.(steering\.pump\.|hydraulic\.pump$|pump\.(land|bolt|lug|fitting))/.test(
                id,
              )
            ) {
              d.sharedSection = "Pump";
              groups.get("Power steering").push(m);
              m.searchText += " power steering pump";
            }
            if (d.system === "Power steering" && d.section === "Pump") {
              d.sharedSection = "Power steering";
              groups.get("Engine").push(m);
            }
          }
          for (const name of [...groups.keys()].sort()) {
            const row = document.createElement("div"),
              button = document.createElement("button"),
              toggle = document.createElement("button");
            button.textContent = name;
            button.onclick = () => showGroup(name);
            toggle.onclick = () => toggleGroup(name);
            row.append(button, toggle);
            layers.append(row);
            rows.set(name, { button, toggle });
          }
          shadow = floorShadow(false);
          contact = floorShadow(true);
          scene.add(shadow, contact);
          shadow.visible = contact.visible = false;
        })
        .catch((e) => {
          ready = null;
          throw e;
        }));
    },
    start() {
      menu.hidden = false;
      side.scrollTop = 0;
      root.visible = true;
      root.updateMatrixWorld(true);
      reset();
      const params = new URLSearchParams(location.search);
      const group =
        params.get("system") === "Steering"
          ? "Power steering"
          : params.get("system");
      if (groups.has(group)) showGroup(group, params.get("section"),params.get("atf"));
      if(params.has("circuit"))trace.choose(params.get("circuit"),params.get("branch")||0);
      const key = params.get("access");
      if (
        [
          "filter",
          "switch",
          "socket",
          "e11",
          "coupled",
          ...reviewModes,
        ].includes(key)
      )
        inspectAccess(key);
    },
    close() {
      trace.cleanLabels();
      atf.reset();
      access.close();
      root.visible = false;
      menu.hidden = true;
      if (shadow) shadow.visible = contact.visible = false;
    },
    pick(ray) {
      if (access.active) return;
      const hit = ray
        .intersectObjects(
          parts.filter((m) => m.visible),
          false,
        )
        .find(
          ({ object, point }) =>
            !cuts.has(object) ||
            cuts.get(object).plane.distanceToPoint(point) >= -1e-6,
        );
      if(hit)trace.resume();
      if(trace.active&&hit)hidden.delete(hit.object);
      const leaving=trace.active&&!identify(hit?.object.userData.occurrence);
      setSelected(hit?.object || null);
      cut =
        cuts.get(selected) || (!selected ? [...cuts.values()].at(-1) : null);
      sync(leaving,true);
    },
  };
}
