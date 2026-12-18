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
    spot(0, 0, 14, 29.2, 0.61);
    for (const z of [-14, 0, 14]) spot(0, z, 11, 12.2, 0.82);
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
  let root,
    loading,
    active = false,
    preset = "Orbit",
    run = 0;
  const panel = document.createElement("div");
  panel.id = "structure";
  panel.hidden = true;
  panel.innerHTML = `<div class="ref-title"><strong>Body reference</strong> <span>3.6R Limited · Estimated surfaces</span></div>
  <div class="ref-row"><button>Orbit</button><button>Front</button><button>Side</button><button>Rear</button><button>Top</button><button>Axles</button></div>
  <label class="ref-light">Studio light <input type="range" min="-314" max="314" step="1" value="100"/></label>
  <div class="ref-data">4,780 × 1,820 × 1,670 mm · Rails stowed</div>
  <div class="ref-row"><button data-body>Hide body</button><button data-wheels>Hide wheels</button><a target="_blank" rel="noopener" href="https://www.carmanualsonline.info/subaru-legacy-2010-5-g-owners-manual/40/">Manual 12-2</a></div>`;
  art.append(panel);
  const rotation = panel.querySelector(".ref-light input");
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
    const direction = {
      Orbit: [36, 6, 39],
      Front: [0, 2, 44],
      Rear: [-0.001, 2, -44],
      Side: [42, 0, 0],
      Top: [0, 45, 0.001],
      Axles: [0, 45, 0.001],
    }[preset];
    frame(
      new Vector3(
        preset === "Orbit" ? -3.6 : 0,
        preset === "Axles" ? 0 : 8,
        -14.7,
      ),
      { Axles: 32, Orbit: 52.5, Front: 31, Rear: 31, Side: 55, Top: 32 }[
        preset
      ],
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
    showBody = !showBody;
    if (showBody && preset === "Axles") preset = "Top";
    if (!showBody) showWheels = true;
    apply();
  };
  wheels.onclick = () => {
    showWheels = !showWheels;
    apply();
  };
  async function open() {
    view(0);
    const token = ++run;
    nav.disabled = true;
    nav.textContent = "Loading body…";
    try {
      loading ??= Promise.all([
        new GLTFLoader().loadAsync("./assets/structure.glb"),
        new RGBELoader().loadAsync("./assets/studio.hdr").catch(() => null),
      ]);
      const [glb, environment] = await loading;
      if (token !== run) return;
      if (!root) {
        root = glb.scene;
        root.scale.setScalar(10);
        floor = floorShadow(false);
        contact = floorShadow(true);
        scene.add(root, floor, contact);
        sky = environment;
        if (sky) sky.mapping = EquirectangularReflectionMapping;
      }
      rotation.disabled = !sky;
      if (sky) {
        scene.environment = sky;
        scene.environmentIntensity = 0.74;
        scene.environmentRotation.y = rotation.valueAsNumber / 100;
        for (const [light, power] of lights) light.intensity = power * 0.17;
      }
      root.visible = true;
      document.querySelector("h1").textContent = "Outback body study";
      active = true;
      objects.forEach((o) => (o.visible = false));
      side
        .querySelectorAll(".active")
        .forEach((b) => b.classList.remove("active"));
      nav.classList.add("active");
      panel.hidden = false;
      art.classList.add("studying");
      preset = "Orbit";
      showBody = true;
      showWheels = true;
      apply();
      fit();
      draw();
    } catch (error) {
      loading = undefined;
      console.error(error);
      nav.textContent = "Retry body reference";
    } finally {
      nav.disabled = false;
      if (loading) nav.innerHTML = "<span>09</span>Body reference";
    }
  }
  nav.onclick = open;
  return {
    get camera() {
      if (!active || preset !== "Orbit") return cam;
      const distance = 82;
      camera.position
        .copy(cam.position)
        .addScaledVector(
          cam.getWorldDirection(new Vector3()),
          Math.hypot(36, 6, 39) - distance,
        );
      camera.quaternion.copy(cam.quaternion);
      camera.aspect = cam.right / cam.top;
      camera.fov = (360 / Math.PI) * Math.atan(cam.top / (cam.zoom * distance));
      camera.updateProjectionMatrix();
      return camera;
    },
    get verticalSpan() {
      return { Axles: 48, Orbit: 30, Front: 24, Rear: 24, Side: 25, Top: 55 }[
        preset
      ];
    },
    open,
    fit,
    labels,
    get active() {
      return active;
    },
    close() {
      run++;
      if (!active) return;
      document.querySelector("h1").textContent = "Power steering system";
      active = false;
      root.visible = floor.visible = contact.visible = false;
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
