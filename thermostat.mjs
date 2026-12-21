// Use the same helix parameter for both the installed mesh and the cut faces.
// Work from cold coordinates each time so repeated scrubbing cannot drift.
const valveRest = new WeakMap();
export function valveMotion(mesh, id, mm, cap = false) {
  if (!/^ez\.centre\.thermostat\.(poppet|capsule|spring)$/.test(id)) return;
  const geom = mesh.geometry;
  let state = valveRest.get(geom);
  if ((state?.mm ?? 0) === mm) return;
  const pos = geom.attributes.position;
  if (!state) {
    const rest = Float32Array.from({length:pos.count}, (_,i)=>pos.getX(i));
    const travel = rest.map((x,i) => {
      if (!id.endsWith(".spring")) return 1;
      const phase = Math.atan2(pos.getY(i)+.156,cap ? 0 : .145-pos.getZ(i))/(2*Math.PI);
      const turns = phase+Math.round((1000*x-139)/4.4-phase);
      return Math.min(1, Math.max(0,turns/5));
    });
    state = {rest, travel};
    valveRest.set(geom,state);
  }
  state.mm = mm;
  for (let i=0;i<pos.count;i++)
    pos.setX(i,state.rest[i]-.001*mm*state.travel[i]);
  pos.needsUpdate = true;
  geom.computeBoundingBox();
  geom.computeBoundingSphere();
}
