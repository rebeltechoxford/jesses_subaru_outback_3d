import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Vector3 } from "three";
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
  let root,
    loading,
    active = false,
    preset = "Orbit",
    run = 0;
  const panel = document.createElement("div");
  panel.id = "structure";
  panel.hidden = true;
  panel.innerHTML = `<div class="ref-title"><strong>Body reference</strong> <span>Phase 02 · Estimated contours</span></div>
  <div class="ref-row"><button>Orbit</button><button>Side</button><button>Top</button><button>Axles</button></div>
  <div class="ref-data">4,780 × 1,820 × 1,670 mm · Rails stowed</div>
  <div class="ref-row"><button data-body>Hide body</button><button data-wheels>Hide wheels</button><a target="_blank" rel="noopener" href="https://www.carmanualsonline.info/subaru-legacy-2010-5-g-owners-manual/40/">Manual 12-2</a></div>`;
  art.append(panel);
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
    body.textContent = showBody ? "Hide body" : "Show body";
    wheels.textContent = showWheels ? "Hide wheels" : "Show wheels";
    wheels.disabled = !showBody && preset !== "Axles";
    for (const b of panel.querySelectorAll(".ref-title + .ref-row button"))
      b.classList.toggle("on", b.textContent === preset);
    draw();
  }
  function fit() {
    const direction = {
      Orbit: [28, 18, 34],
      Side: [42, 0, 0],
      Top: [0, 45, 0.001],
      Axles: [0, 45, 0.001],
    }[preset];
    frame(
      new Vector3(0, preset === "Axles" ? 0 : 8, -14.7),
      { Axles: 32, Orbit: 58, Side: 57, Top: 32 }[preset],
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
      loading ??= new GLTFLoader().loadAsync("./assets/structure.glb");
      const glb = await loading;
      if (token !== run) return;
      if (!root) {
        root = glb.scene;
        root.scale.setScalar(10);
        scene.add(root);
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
    get verticalSpan() {
      return { Axles: 48, Orbit: 43, Side: 31, Top: 64 }[preset];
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
      root.visible = false;
      nav.classList.remove("active");
      panel.hidden = true;
      art.classList.remove("studying");
      for (const [e] of marks) e.hidden = true;
    },
  };
}
