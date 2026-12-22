import {useEffect,useRef} from "react";

type Area={rings:{xz:number[]}[]};
type Line={xyz:number[]};
export type City={
  frame:{width_m:number;depth_m:number};
  buildings:(Area&{render:boolean})[];
  water:(Area|Line)[];
  roads:(Line&{width:number})[];
  landuse:(Area&{kind:string})[];
  vegetation:{generated?:number;limited?:boolean;instances:{id?:string;x:number;z:number}[]};
  skipped:number;
};

export function CityOverlay({city}:{city:City}){
  const canvas=useRef<HTMLCanvasElement>(null);
  useEffect(()=>{
    const element=canvas.current!;
    const {width_m:w,depth_m:d}=city.frame;
    const scale=1536/Math.max(w,d);
    element.width=Math.max(1,Math.round(w*scale));
    element.height=Math.max(1,Math.round(d*scale));
    const ctx=element.getContext("2d");
    if(!ctx)return;
    ctx.scale(element.width/w,element.height/d);
    function area(c:CanvasRenderingContext2D,item:Area,fill:string,stroke:string){
      c.beginPath();
      for(const {xz} of item.rings){
        c.moveTo(xz[0],xz[1]);
        for(let i=2;i<xz.length;i+=2)c.lineTo(xz[i],xz[i+1]);
        c.closePath();
      }
      c.fillStyle=fill;c.fill("evenodd");
      c.strokeStyle=stroke;c.lineWidth=1.6/scale;c.stroke();
    }
    function line(c:CanvasRenderingContext2D,{xyz}:Line,color:string,width:number){
      c.beginPath();c.strokeStyle=color;c.lineWidth=Math.max(2/scale,width);
      c.moveTo(xyz[0],xyz[2]);
      for(let i=3;i<xyz.length;i+=3)c.lineTo(xyz[i],xyz[i+2]);
      c.stroke();
    }
    for(const p of city.landuse)area(ctx,p,"#82dd7933","#85c69799");
    for(const p of city.water){
      if("rings" in p)area(ctx,p,"#229ce888","#62d9ff");
      else line(ctx,p,"#62d9ff",3);
    }
    for(const p of city.roads)line(ctx,p,"#f8d58acc",p.width);
    for(const p of city.buildings)if(p.render)area(ctx,p,"#55d4ef77","#b5f4ff");
    for(const p of city.vegetation.instances){
      ctx.fillStyle=p.id?.startsWith('forest:')?'#36d1a3':'#a7f777';
      ctx.beginPath();ctx.arc(p.x,p.z,Math.max(3/scale,1),0,2*Math.PI);ctx.fill();
    }
  },[city]);
  return <canvas data-city-layer ref={canvas} aria-hidden style={{position:"absolute",inset:0,width:"100%",height:"100%",pointerEvents:"none"}}/>;
}
