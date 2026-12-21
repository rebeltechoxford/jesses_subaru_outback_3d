// Estimated dimensions correspond to wipers11.py. Coordinates in the glass plane.
const rad = Math.PI / 180;
export function linkage(degrees) {
  const a = (344 + degrees) * rad;
  const x = 393 + 44 * Math.cos(a), y = 44 * Math.sin(a);
  const d = Math.hypot(x - 570, y);
  const t = (Math.atan2(y, x - 570) + 2*Math.PI) % (2*Math.PI) +
    Math.acos((d*d + 65*65 - 169*169) / (130*d));
  const dx = 65*Math.cos(t), dy = 65*Math.sin(t);
  return {x,y,dx,dy,t,rod: Math.atan2(dy-y,570+dx-x)};
}
const parked=linkage(0);
function height(co,x,y) {
  let z=0;
  for(let i=3;i>=0;i--){
    let a=0;
    for(let j=4;j>=0;j--)a=a*(y/800)+co[i*5+j];
    z=z*(x*x/640000)+a;
  }
  return z;
}
// Index the modeled glass triangles in 40 mm cells. Interpolate actual height
// inside the boundary, using the fitted plane only below the glass at the pivot.
export function glassSurface(geometry,project,fallback) {
  const p=geometry.attributes.position,idx=geometry.index;
  const points=Array.from({length:p.count},(_,i)=>project(p.getX(i)*1000,-p.getZ(i)*1000,p.getY(i)*1000));
  const cells=new Map(), bin=x=>Math.floor(x/40);
  for(let i=0;i<(idx?.count??p.count);i+=3){
    const [a,b,c]=[0,1,2].map(j=>points[idx?idx.getX(i+j):i+j]);
    const dx=b[0]-a[0],dy=b[1]-a[1],ex=c[0]-a[0],ey=c[1]-a[1];
    const det=dx*ey-dy*ex;
    if(Math.abs(det)<1e-6)continue;
    const tri={a,dx,dy,ex,ey,det,dz:b[2]-a[2],ez:c[2]-a[2]};
    const xs=[a[0],b[0],c[0]],ys=[a[1],b[1],c[1]];
    for(let x=bin(Math.min(...xs));x<=bin(Math.max(...xs));x++)
      for(let y=bin(Math.min(...ys));y<=bin(Math.max(...ys));y++){
        const key=x+128*y;
        if(!cells.has(key))cells.set(key,[]);
        cells.get(key).push(tri);
      }
  }
  return (x,y)=>{
    for(const t of cells.get(bin(x)+128*bin(y))||[]){
      const u=x-t.a[0],v=y-t.a[1];
      const r=(u*t.ey-v*t.ex)/t.det,s=(v*t.dx-u*t.dy)/t.det;
      if(r>=-1e-6&&s>=-1e-6&&r+s<=1.000001)return t.a[2]+t.dz*r+t.ez*s;
    }
    return fallback(x,y);
  };
}
const sourcePositions=new WeakMap();
export function makeSweep(ms,rear) {
  const movers=ms.filter(m=>m.userData.sweep && (m.userData.sweep==="rear")===rear);
  const co=movers.find(m=>m.userData.glassFit).userData.glassFit;
  const [oy,oz,b,c]=rear?[3575,1236,-.77,.638]:[400,1105,.835,.55];
  const l=Math.hypot(b,c),uy=b/l,uz=c/l,ny=rear?uz:-uz,nz=rear?-uy:uy;
  const glass=ms.find(m=>m.userData.occurrence===(rear?"ref.hatch.glass":"ref.windshield"));
  const surface=glassSurface(glass.geometry,(x,y,z)=>[x,(y-oy)*uy+(z-oz)*uz,(y-oy)*ny+(z-oz)*nz],(x,y)=>height(co,x,y));
  const records=movers.map(m=>{
    const pos=m.geometry.attributes.position;
    if(!sourcePositions.has(pos))sourcePositions.set(pos,pos.clone());
    const source=sourcePositions.get(pos);
    const lip=m.userData.part.endsWith("rubber edge");
    const flex=!!m.userData.blade||/arm|cap|hinge|spring|rubber/i.test(m.userData.part);
    const points=[];
    for(let i=0;i<pos.count;i++){
      const x=source.getX(i)*1000,y=-source.getZ(i)*1000-oy,z=source.getY(i)*1000-oz;
      const v=y*uy+z*uz;
      points.push([x,v,y*ny+z*nz-(flex?height(co,x,v):0)]);
    }
    if(lip){
      const low=Math.min(...points.map(p=>p[2]));
      for(const p of points)p[2]+=.05-low;
    }
    return {m,pos,points,flex};
  });
  return degrees=>{
    const k=linkage(degrees);
    for(const {m,pos,points,flex} of records){
      const mode=m.userData.sweep;
      let a=k.t-parked.t, x0=mode==="driver"?570:-44, y0=0,dx=0,dy=0;
      if(mode==="rear"){x0=48;a=-Math.PI*(1-Math.cos(degrees*rad))*.45}
      if(mode==="crank"){x0=393;a=degrees*rad}
      if(mode==="rod"){x0=parked.x;y0=parked.y;a=k.rod-parked.rod;dx=k.x-x0;dy=k.y-y0}
      if(mode==="tie"){a=0;dx=k.dx-parked.dx;dy=k.dy-parked.dy}
      const ca=Math.cos(a),sa=Math.sin(a);
      for(let i=0;i<points.length;i++){
        const [u,v,h]=points[i];
        const x=x0+dx+ca*(u-x0)-sa*(v-y0),y=y0+dy+sa*(u-x0)+ca*(v-y0);
        const z=h+(flex?surface(x,y):0);
        pos.setXYZ(i,x*.001,(oz+uz*y+nz*z)*.001,-(oy+uy*y+ny*z)*.001);
      }
      pos.needsUpdate=true;
      m.geometry.computeVertexNormals();
      m.geometry.computeBoundingBox();
      m.geometry.computeBoundingSphere();
    }
  };
}

export function wiperControls(panel,draw) {
  const row=document.createElement("div");
  row.className="ref-row";
  row.hidden=true;
  row.innerHTML='<button data-run>Wipe</button><input style="min-width:54px;flex:1" type="range" min="0" max="360" value="0" aria-label="Wiper cycle"><button data-park>Park</button>';
  panel.append(row);
  const [run,park]=row.querySelectorAll("button"),slider=row.querySelector("input");
  let section="",timer=0,move;
  const set=v=>{slider.value=v;move(+slider.value);draw()};
  function stop(){cancelAnimationFrame(timer);timer=0;run.textContent="Wipe"}
  park.onclick=()=>{stop();set(0)};
  slider.oninput=()=>{stop();set(slider.value)};
  run.onclick=()=>{
    if(timer)return stop();
    run.textContent="Pause";
    const start=performance.now()-(+slider.value%360)*6;
    const tick=t=>{
      const v=Math.max(0,(t-start)/6);
      if(v>=360){stop();set(0);return}
      set(v);
      timer=requestAnimationFrame(tick);
    };
    timer=requestAnimationFrame(tick);
  };
  return (name,ms)=>{
    if(section===name)return;
    if(move){stop();move(0);slider.value=0;move=null}
    section=name;
    row.hidden=!["Front wipers","Rear wiper"].includes(name);
    if(!row.hidden){move=makeSweep(ms,name==="Rear wiper");move(0)}
  };
}
