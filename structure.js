import { anatomyStudy } from "./anatomy.js";
import { engineStudy } from "./engine.js";
import { upstreamStudy } from "./upstream.js";
import { parkingStudy } from "./parking.js";
import { absStudy } from "./abs.js";
import { brakeStudy } from "./brake-control.js";
import { suspensionStudy } from "./suspension.js";
import { frameStudy } from "./frames.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import {
  PerspectiveCamera,
  Vector3,
  PlaneGeometry,
  MeshBasicMaterial,
  Mesh,
  CanvasTexture,
  EquirectangularReflectionMapping,
} from "three";

// Soft underbody occlusion and small contact patches stay on the ground as the
// vehicle rotates. They are display aids, never part of the measurement mesh.
function floorShadow(wheels) {
  const canvas = document.createElement("canvas");
  canvas.width = 512;
  canvas.height = 1024;
  const g = canvas.getContext("2d");
  g.scale(16, 16);
  g.translate(16, 32);
  function spot(x, z, w, h, opacity) {
    g.save();
    g.translate(x, z);
    g.scale(w, h);
    const gradient = g.createRadialGradient(0, 0, 0, 0, 0, 1);
    gradient.addColorStop(0, `rgba(11,15,21,${opacity})`);
    gradient.addColorStop(0.5, `rgba(11,15,21,${opacity * 0.57})`);
    gradient.addColorStop(1, "rgba(11,15,21,0)");
    g.fillStyle = gradient;
    g.fillRect(-1, -1, 2, 2);
    g.restore();
  }
  if (wheels) {
    for (const x of [-7.75, 7.75])
      for (const z of [-13.7, 13.7]) {
        spot(x, z, 4.4, 5.2, 0.55);
        spot(x, z, 1.95, 2, 0.87);
        spot(x, z, 1.3, 1.4, 0.9);
      }
  } else {
    spot(0, 0, 14, 29.2, 0.7);
    for (const z of [-14, 0, 14]) spot(0, z, 11, 12.2, 0.95);
  }
  const plane = new Mesh(
    new PlaneGeometry(32, 64),
    new MeshBasicMaterial({
      map: new CanvasTexture(canvas),
      transparent: true,
      depthWrite: false,
      toneMapped: false,
    }),
  );
  plane.position.set(0, -0.015, -13.7);
  plane.rotation.x = -Math.PI / 2;
  return plane;
}
export function structureViewer({
  scene,
  art,
  side,
  cam,
  frame,
  draw,
  view,
  objects,
}) {
  // Match the orthographic scale at the target while giving Orbit a
  // photographic field of view. Elevations retain parallel projection.
  const camera = new PerspectiveCamera(30, 1, 0.5, 250);
  const lights = scene.children
    .filter((o) => o.isLight)
    .map((o) => [o, o.intensity]);
  const original = scene.environment,
    strength = scene.environmentIntensity;
  let floor, contact, sky;
  const lighting = new Map();
  function environment(key) {
    if (!lighting.has(key)) {
      const request = new RGBELoader()
        .loadAsync("./assets/" + key + ".hdr")
        .then((map) => {
          map.mapping = EquirectangularReflectionMapping;
          return map;
        })
        .catch(() => {
          lighting.delete(key);
          return null;
        });
      lighting.set(key, request);
    }
    return lighting.get(key);
  }
  let root,
    loading,
    active = false,
    preset = "Orbit",
    run = 0;
  const panel = document.createElement("div");
  panel.id = "structure";
  panel.hidden = true;
  panel.innerHTML = `<div class="ref-title"><strong>Body reference</strong> <span>3.6R Limited · Estimated surfaces</span></div>
  <div class="ref-row"><button>Orbit</button><button>Front</button><button>Lamp</button><button>Side</button><button>Rear</button><button>Top</button><button>Axles</button></div>
  <div class="ref-light"><select aria-label="Environment"><option value="daylight">Daylight</option><option value="studio">Studio</option></select><label for="light-angle">Light angle</label><input id="light-angle" type="range" min="-314" max="314" step="1" value="-70"/></div>
  <div class="ref-row"><select aria-label="Vehicle finish" style="flex:1;min-width:0"><option value="owner">Gray-blue · Estimated</option><option value="reference">Silver reference</option></select><span style="font-size:12px">Moonroof · Nav</span></div>
  <div class="ref-data">4,780 × 1,820 × 1,670 mm · Rails stowed</div>
  <div class="ref-row"><button data-body>Hide body</button><button data-wheels>Hide wheels</button><a target="_blank" rel="noopener" href="https://www.carmanualsonline.info/subaru-legacy-2010-5-g-owners-manual/40/">Manual 12-2</a></div>`;
  art.append(panel);
  const rotation = panel.querySelector(".ref-light input");
  const mode = panel.querySelector("select");
  const lightingStatus = panel.querySelector(".ref-title span");
  function setLight(texture) {
    sky = texture;
    scene.environment = sky || original;
    scene.environmentIntensity = sky ? 0.74 : strength;
    scene.environmentRotation.y = sky ? rotation.valueAsNumber / 100 : 0;
    rotation.disabled = !sky;
    for (const [light, power] of lights)
      light.intensity = power * (sky?.isTexture ? 0.17 : 1);
    lightingStatus.textContent = sky
      ? "3.6R Limited · Estimated surfaces"
      : "Room lighting · Estimated surfaces";
  }
  mode.onchange = async () => {
    const key = mode.value,
      token = run;
    lightingStatus.textContent = "Loading light…";
    const texture = await environment(key);
    if (token !== run || !active || mode.value !== key) return;
    setLight(texture);
    draw();
  };
  rotation.oninput = () => {
    if (active && sky) {
      scene.environmentRotation.y = rotation.valueAsNumber / 100;
      draw();
    }
  };
  const nav = document.createElement("button");
  nav.innerHTML = "<span>09</span>Body reference";
  side.insertAdjacentHTML("beforeend", "<small>VEHICLE STRUCTURE</small>");
  side.append(nav);
  const finishChoice = panel.querySelector('[aria-label="Vehicle finish"]');
  const paintPairs = new Map();
  function applyFinish() {
    if (!root) return;
    for (const o of root.children) {
      if (!o.isMesh) continue;
      if (!paintPairs.has(o)) {
        const paint = o.material.name.includes("Ice silver metallic");
        const seat = /^ref\.(LH|RH)\.(backrest|rest)\d+$/.test(
          o.userData.occurrence,
        );
        if (!paint && !seat) continue;
        const vehicle = o.material.clone();
        vehicle.color.set(paint ? 0x637689 : 0x453f40);
        if (seat) vehicle.roughness = 0.84;
        paintPairs.set(o, [o.material, vehicle]);
      }
      o.material = paintPairs.get(o)[finishChoice.value === "owner" ? 1 : 0];
    }
  }
  finishChoice.onchange = () => {
    applyFinish();
    draw();
  };
  const bodyControls = Array.from(panel.children);
  const study = frameStudy({ scene, art, cam, draw, frame, side });
  const suspension = suspensionStudy({ scene, side, frame, draw });
  const brakes = brakeStudy({ scene, side, frame, draw });
  const abs = absStudy({ scene, side, frame, draw });
  const parking = parkingStudy({ scene, side, frame, draw });
  const upstream = upstreamStudy({ scene, side, frame, draw });
  const anatomy = anatomyStudy({ scene, frame, side, draw, cam, floorShadow });
  const engine = engineStudy({ scene, side, frame, draw });
  let running = suspension;
  let onRunning = false;
  let inspectingFrames = false;
  const marks = [
    ["Front · 1,550 mm", 0, 0, 0],
    ["2,740 mm", 0, 0, -13.7],
    ["Rear · 1,550 mm", 0, 0, -27.4],
  ].map(([name, x, y, z]) => {
    const e = document.createElement("span");
    e.className = "ref-mark";
    e.hidden = true;
    e.textContent = name;
    art.append(e);
    return [e, new Vector3(x, y, z)];
  });
  function labels() {
    if (!active) return;
    if (onRunning) return running===anatomy?anatomy.labels(art):undefined;
    if (inspectingFrames) return study.labels();
    const canvas = art.querySelector("canvas");
    for (const [e, p] of marks) {
      e.hidden = preset !== "Axles";
      const point = p.clone().project(cam);
      e.style.left = ((point.x + 1) * canvas.clientWidth) / 2 + "px";
      e.style.top = ((1 - point.y) * canvas.clientHeight) / 2 + "px";
    }
  }
  const body = panel.querySelector("[data-body]"),
    wheels = panel.querySelector("[data-wheels]");
  let showBody = true,
    showWheels = true;
  function apply() {
    for (const mesh of root.children) {
      const layer = mesh.userData.layer;
      mesh.visible =
        layer === "datum"
          ? !showBody
          : layer === "wheel"
            ? showWheels
            : showBody;
    }
    floor.visible = showBody;
    contact.visible = showWheels && preset !== "Axles";
    body.textContent = showBody ? "Hide body" : "Show body";
    wheels.textContent = showWheels ? "Hide wheels" : "Show wheels";
    wheels.disabled = !showBody && preset !== "Axles";
    for (const b of panel.querySelectorAll(".ref-title + .ref-row button"))
      b.classList.toggle("on", b.textContent === preset);
    draw();
  }
  function fit() {
    if (onRunning) return running.fit();
    if (inspectingFrames) return study.fit();
    const direction = {
      Orbit: [39, 4.5, 36],
      Front: [0, 2, 44],
      Lamp: [28, 3, 36],
      Rear: [-0.001, 2, -44],
      Side: [42, 0, 0],
      Top: [0, 45, 0.001],
      Axles: [0, 45, 0.001],
    }[preset];
    frame(
      preset === "Lamp"
        ? new Vector3(6.67, 8.2, 6.42)
        : new Vector3(
            preset === "Orbit" ? -3.6 : 0,
            preset === "Axles" ? 0 : 8,
            -14.7,
          ),
      {
        Axles: 32,
        Orbit: 53.5,
        Lamp: 9.4,
        Front: 31,
        Rear: 31,
        Side: 55,
        Top: 32,
      }[preset],
      new Vector3(...direction),
    );
  }
  for (const b of panel.querySelector(".ref-row").children)
    b.onclick = () => {
      preset = b.textContent;
      showBody = preset !== "Axles";
      showWheels = true;
      apply();
      fit();
      draw();
    };
  body.onclick = () => {
    if (preset === "Lamp") {
      preset = "Front";
      fit();
    }
    showBody = !showBody;
    if (showBody && preset === "Axles") preset = "Top";
    if (!showBody) showWheels = true;
    apply();
  };
  wheels.onclick = () => {
    showWheels = !showWheels;
    apply();
  };
  async function open(
    frames = false,
    underside = false,
    bs = false,
    gear = false,
  ) {
    view(0);
    art.classList.toggle("assembling", gear === "anatomy");
    const token = ++run;
    const hydraulics = gear === "abs";
    const epb =
      gear === "epb" ||
      gear === "epb-tank" ||
      gear === "epb-exhaust" ||
      gear === "epb-wrap";
    const whole = gear === "anatomy";
    const engineOn = gear === "engine";
    const upstreamOn = gear === "front-exhaust";
    const controls =
      whole ||
      engineOn ||
      upstreamOn ||
      epb ||
      hydraulics ||
      gear === "brake-control";
    const current = whole
      ? anatomy
      : engineOn
        ? engine
        : upstreamOn
          ? upstream
          : epb
            ? parking
            : hydraulics
              ? abs
              : controls
                ? brakes
                : suspension;
    const button = gear ? current.nav : frames ? study.nav : nav;
    const label = whole
      ? "<span>◎</span>Full model"
      : engineOn
        ? "<span>16</span>EZ36D engine"
        : upstreamOn
          ? "<span>15</span>Front exhaust"
          : epb
            ? "<span>14</span>Parking brake"
            : hydraulics
              ? "<span>13</span>ABS &amp; brake lines"
              : controls
                ? "<span>12</span>Brake controls"
                : gear
                  ? "<span>11</span>Suspension"
                  : frames
                    ? "<span>10</span>Subframes"
                    : "<span>09</span>Body reference";
    button.disabled = true;
    button.textContent = whole
      ? "Loading vehicle…"
      : engineOn
        ? "Loading engine…"
        : controls
          ? "Loading controls…"
          : gear
            ? "Loading suspension…"
            : frames
              ? "Loading structure…"
              : "Loading body…";
    try {
      if (!frames && !controls)
        loading ??= new GLTFLoader().loadAsync("./assets/structure.glb");
      const [glb, light] = await Promise.all([
        gear ? current.load(loading, study) : frames ? study.load() : loading,
        environment(frames || gear ? "studio" : mode.value),
      ]);
      if (token !== run) return;
      if (!frames && !gear && !root) {
        root = glb.scene;
        applyFinish();
        root.scale.setScalar(10);
        floor = floorShadow(false);
        contact = floorShadow(true);
        scene.add(root, floor, contact);
      }
      setLight(light);
      inspectingFrames = frames;
      running = current;
      onRunning = !!gear;
      if ((frames || gear) && light) scene.environmentIntensity = 1.08;
      document.querySelector("#shop").textContent =
        frames || gear ? "Body" : "Subframes";
      const next = gear
        ? typeof gear === "string"
          ? "#" + gear
          : "#suspension"
        : frames
          ? underside
            ? bs
              ? "#datums"
              : "#underbody"
            : "#frames"
          : "#structure";
      if (window.location.hash !== next)
        window.history.replaceState(null, "", next);
      if (root) root.visible = !frames && !gear;
      document.querySelector("h1").textContent = whole
        ? "Outback · Full model"
        : engineOn
          ? "Outback engine"
          : upstreamOn
            ? "Outback exhaust"
            : controls
              ? "Outback brakes"
              : gear
                ? "Outback suspension"
                : frames
                  ? "Outback underbody"
                  : "Outback body study";
      active = true;
      objects.forEach((o) => (o.visible = false));
      side
        .querySelectorAll(".active")
        .forEach((b) => b.classList.remove("active"));
      button.classList.add("active");
      panel.replaceChildren(
        ...(gear ? [running.panel] : frames ? [study.panel] : bodyControls),
      );
      panel.scrollTop = 0;
      panel.hidden = false;
      art.classList.add("studying");
      if (gear) {
        preset = "Running";
        running.start(gear);
        return;
      }
      if (frames) {
        preset = "Frames";
        study.start(underside, bs);
        return;
      }
      preset = "Orbit";
      showBody = true;
      showWheels = true;
      apply();
      fit();
      draw();
    } catch (error) {
      if (!frames) loading = undefined;
      console.error(error);
      button.textContent = whole
        ? "Retry full model"
        : controls
          ? "Retry brake controls"
          : gear
            ? "Retry suspension"
            : frames
              ? "Retry subframes"
              : "Retry body reference";
    } finally {
      if (token === run) art.classList.remove("assembling");
      button.disabled = false;
      if (button.textContent.startsWith("Loading")) button.innerHTML = label;
    }
  }
  nav.onclick = () => open();
  anatomy.nav.onclick = () => open(false, false, false, "anatomy");
  engine.nav.onclick = () => open(false, false, false, "engine");
  upstream.nav.onclick = () => open(false, false, false, "front-exhaust");
  parking.nav.onclick = () => open(false, false, false, "epb");
  abs.nav.onclick = () => open(false, false, false, "abs");
  brakes.nav.onclick = () => open(false, false, false, "brake-control");
  suspension.nav.onclick = () => open(false, false, false, true);
  study.nav.onclick = () => open(true, true);
  return {
    get camera() {
      if (!active || !["Orbit", "Lamp"].includes(preset)) return cam;
      const lamp = preset === "Lamp";
      const distance = lamp ? 19 : 82;
      camera.position
        .copy(cam.position)
        .addScaledVector(
          cam.getWorldDirection(new Vector3()),
          (lamp ? Math.hypot(28, 3, 36) : Math.hypot(39, 4.5, 36)) - distance,
        );
      camera.quaternion.copy(cam.quaternion);
      camera.aspect = cam.right / cam.top;
      camera.fov = (360 / Math.PI) * Math.atan(cam.top / (cam.zoom * distance));
      camera.updateProjectionMatrix();
      return camera;
    },
    toggleStudy() {
      open(!onRunning && !inspectingFrames);
    },
    pick(ray) {
      if (onRunning) return running.pick(ray);
      if (inspectingFrames) study.pick(ray);
    },
    get verticalSpan() {
      if (onRunning) return running.verticalSpan;
      if (inspectingFrames) return study.verticalSpan;
      return {
        Axles: 48,
        Orbit: 30,
        Lamp: 5.6,
        Front: 24,
        Rear: 24,
        Side: 25,
        Top: 55,
      }[preset];
    },
    open,
    fit,
    labels,
    get active() {
      return active;
    },
    close() {
      run++;
      art.classList.remove("assembling");
      if (!active) return;
      document.querySelector("h1").textContent = "Power steering system";
      active = false;
      study.close();
      running.close();
      onRunning = false;
      document.querySelector("#shop").textContent = "Buy parts";
      if (
        [
          "#structure",
          "#frames",
          "#underbody",
          "#datums",
          "#suspension",
          "#brakes",
          "#clearance",
          "#wells",
          "#review",
          "#contacts",
          "#linked",
          "#brake-control",
          "#abs",
          "#epb",
          "#epb-tank",
          "#epb-exhaust",
          "#epb-wrap",
          "#front-exhaust",
          "#anatomy",
          "#engine",
        ].includes(window.location.hash)
      )
        window.history.replaceState(
          null,
          "",
          window.location.pathname + window.location.search,
        );
      inspectingFrames = false;
      if (root) root.visible = floor.visible = contact.visible = false;
      scene.environment = original;
      scene.environmentIntensity = strength;
      scene.environmentRotation.y = 0;
      for (const [light, power] of lights) light.intensity = power;
      nav.classList.remove("active");
      panel.hidden = true;
      art.classList.remove("studying");
      for (const [e] of marks) e.hidden = true;
    },
  };
}
