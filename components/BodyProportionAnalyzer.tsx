"use client";
import {useRef,useState} from "react";
type Props={onResult?:(result:any)=>void};
export default function BodyProportionAnalyzer({onResult}:Props){
 const input=useRef<HTMLInputElement>(null);const [busy,setBusy]=useState(false);const [result,setResult]=useState<any>(null);const [error,setError]=useState("");
 async function analyze(file?:File){
  if(!file)return;setBusy(true);setError("");setResult(null);
  try{
   const vision=await import("@mediapipe/tasks-vision");
   const {FilesetResolver,PoseLandmarker}=vision;
   const fileset=await FilesetResolver.forVisionTasks("https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm");
   const landmarker=await PoseLandmarker.createFromOptions(fileset,{baseOptions:{modelAssetPath:"https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task",delegate:"CPU"},runningMode:"IMAGE",numPoses:1});
   const bitmap=await createImageBitmap(file);const output=landmarker.detect(bitmap);bitmap.close();landmarker.close();
   const points=output.landmarks?.[0];if(!points||points.length<33)throw new Error("A clear full-body image was not detected. Try a well-lit, straight-on, head-to-toe image.");
   const distance=(a:number,b:number)=>Math.hypot(points[a].x-points[b].x,points[a].y-points[b].y);
   const shoulder=distance(11,12),hip=distance(23,24),torso=distance(11,23)+distance(12,24);
   const visibility=[11,12,23,24,27,28].every(i=>(points[i].visibility??0)>.45);
   if(!visibility)throw new Error("Key body landmarks are obscured. Please use a clear, full-length image.");
   const ratio=hip>0?shoulder/hip:null;
   const summary={method:"MediaPipe Pose Landmarker",confidence:"Landmark visibility passed basic threshold",shoulderToHipRatio:ratio?Number(ratio.toFixed(2)):null,shoulderWidthRelative:shoulder,hipWidthRelative:hip,torsoToHipRelative:Number((torso/hip).toFixed(2)),limitations:"2D pose landmarks only. These are image-relative proportions, not centimetre measurements, body-shape diagnosis or a reliable clothing size."};
   setResult(summary);onResult?.(summary);
  }catch(e){setError(e instanceof Error?e.message:"Could not analyse this image.")}
  finally{setBusy(false)}
 }
 return <section className="panel"><h3>AI-assisted proportion estimate</h3><p className="muted">Pose landmarks are calculated in this browser. The image is not uploaded to a StyleOS server by this component.</p><label className="upload"><input ref={input} type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>analyze(e.target.files?.[0])}/><strong>{busy?"Analysing pose…":"Analyse full-body photo"}</strong><span>Fitted, non-revealing clothing · head-to-toe framing</span></label>{error&&<div className="notice">{error}</div>}{result&&<div className="notice"><strong>Pose landmarks detected</strong><p>Shoulder-to-hip image ratio: {result.shoulderToHipRatio??"Unavailable"}</p><small>{result.limitations}</small></div>}</section>
}