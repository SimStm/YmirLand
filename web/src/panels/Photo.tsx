import { useEffect, useRef, useState } from "react";
import type * as THREE from "three";
import { t } from "../i18n";
import type { Lang } from "../types";

export interface Frame {
  renderer: THREE.WebGLRenderer;
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  mesh: THREE.Mesh<THREE.PlaneGeometry,THREE.MeshStandardMaterial>;
  draw: ()=>void;
  capturing?: boolean;
  fullMesh:()=>void;
}

const TILE=1024;

export function Photo({frame,lang,credits,close}:{frame:Frame;lang:Lang;credits:string[];close:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null);
  const surface=useRef<HTMLCanvasElement>(null);
  const viewport=useRef<HTMLDivElement>(null);
  const [size,select]=useState(2048);
  const [done,progress]=useState(0);
  const [full,zoom]=useState(false);
  const [failed,fail]=useState(false);
  const [saving,save]=useState(false);
  const count=(size/TILE)**2;
  const ready=done===count&&!failed;
  useEffect(()=>{
    const element=dialog.current!;
    element.showModal();
    return ()=>element.close();
  },[]);
  useEffect(()=>{
    const canvas=surface.current!;
    const {renderer,scene,mesh}=frame;
    const camera=frame.camera.clone();
    const source=renderer.domElement;
    const width=source.width,height=source.height;
    let id=0,index=0,active=true;
    const restore=()=>{
      if(!active)return;
      active=false;
      frame.capturing=false;
      if(source.isConnected){
        renderer.setSize(source.parentElement?.clientWidth||width,source.parentElement?.clientHeight||height);
        frame.camera.aspect=source.width/source.height;
        frame.camera.updateProjectionMatrix();
        frame.draw();
      }
    };
    function render(){
      if(!active)return;
      try {
        if(renderer.getContext().isContextLost())throw Error();
        const {map,normalMap,aoMap}=mesh.material;
        if([map,normalMap,aoMap].some(texture=>texture&&!texture.image)){
          if(performance.now()-started>15000)throw Error();
          id=requestAnimationFrame(render);return;
        }
        const ctx=canvas.getContext("2d",{willReadFrequently:true});
        if(!ctx||ctx.isContextLost?.())throw Error();
        if(!index){
          frame.capturing=true;
          frame.fullMesh();
          renderer.setSize(TILE,TILE,false);
        }
        const x=index*TILE%size,y=Math.floor(index*TILE/size)*TILE;
        camera.setViewOffset(size,size,x,y,TILE,TILE);
        renderer.render(scene,camera);
        ctx.drawImage(source,x,y);
        progress(++index);
        if(index<count){id=requestAnimationFrame(render);return;}
        if(credits.length){
          const unit=size/1024;
          ctx.fillStyle="#111a25";ctx.fillRect(0,size-50*unit,size,50*unit);
          ctx.font=13*unit+"px sans-serif";ctx.fillStyle="#fff";
          credits.forEach((s,i)=>ctx.fillText(s,10*unit,size-(31-i*19)*unit,size-20*unit));
        }
        restore();
      }catch{restore();fail(true);}
    }
    const started=performance.now();
    canvas.width=canvas.height=size;
    id=requestAnimationFrame(render);
    return ()=>{cancelAnimationFrame(id);restore();canvas.width=canvas.height=1;};
  },[frame,size,credits]);
  function download(){
    save(true);
    surface.current!.toBlob(blob=>{
      save(false);
      if(!blob){fail(true);return;}
      const link=document.createElement("a");
      link.href=URL.createObjectURL(blob);
      link.download="YmirLand-"+size+".png";link.click();
      setTimeout(()=>URL.revokeObjectURL(link.href),30000);
    },"image/png");
  }
  function toggle(){
    zoom(!full);
    requestAnimationFrame(()=>{
      const v=viewport.current;
      if(v)v.scrollTo((v.scrollWidth-v.clientWidth)/2,(v.scrollHeight-v.clientHeight)/2);
    });
  }
  return <dialog className="yl-photo" ref={dialog} aria-label={t(lang,"photoTitleYL")} onCancel={close}>
    <header><strong>{t(lang,"photoTitleYL")}</strong>
      {[2048,4096,8192].map(n=><button key={n} data-photo-size={n} aria-pressed={size===n}
        disabled={saving} onClick={()=>{if(size!==n){progress(0);zoom(false);fail(false);select(n);}}}>{n/1024}K</button>)}
      <button data-zoom disabled={!ready} aria-pressed={full} onClick={toggle}>{full?t(lang,"fitYL"):"1:1"}</button>
      <button data-save-photo disabled={!ready||saving} onClick={download}>{saving?"…":t(lang,"save")+" PNG"}</button>
      <button data-close-photo onClick={close}>{t(lang,ready?"close":"cancel")}</button>
    </header>
    <div className={"yl-proof"+(full?" full":"")} ref={viewport}>
      <canvas ref={surface} data-rendered={ready?size:undefined}/>
    </div>
    <footer><span>{size} × {size} px · RGBA {size**2*4/1048576} MiB</span>
      {failed?<span role="alert">{t(lang,"photoErrorYL")}</span>:<>
        <progress value={done} max={count}/><span>{done} / {count}</span></>}
    </footer>
  </dialog>;
}
