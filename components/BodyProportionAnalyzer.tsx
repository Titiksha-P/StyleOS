"use client";
import {useState} from "react";
type Props={imageData:string;onResult?:(result:any)=>void};
export default function BodyProportionAnalyzer({imageData,onResult}:Props){
 const [busy,setBusy]=useState(false);const [result,setResult]=useState<any>(null);const [error,setError]=useState("");
 async function analyze(){
  if(!imageData)return;setBusy(true);setError("");setResult(null);
  try{
   const vision=await import("@mediapipe/tasks-vision");
   const {FilesetResolver,PoseLandmarker}=vision;
   const fileset=await FilesetResolver.forVisionTasks("https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm");
   const landmarker=await PoseLandmarker.createFromOptions(fileset,{baseOptions:{modelAssetPath:"https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task",delegate:"CPU"},runningMode:"IMAGE",numPoses:1});
   const img=new Image();img.src=imageData;await img.decode();const output=landmarker.detect(img);landmarker.close();
   const points=output.landmarks?.[0];if(!points||points.length<33)throw new Error("A clear full-body pose was not detected. Use a well-lit, straight-on, head-to-toe photo.");
   const distance=(a:number,b:number)=>Math.hypot(points[a].x-points[b].x,points[a].y-points[b].y);
   const shoulder=distance(11,12),hip=distance(23,24),torso=distance(11,23)+distance(12,24);
   const visibility=[11,12,23,24,27,28].every(i=>(points[i].visibility??0)>.45);
   if(!visibility)throw new Error("Key body landmarks are obscured. Try a clearer full-length image.");
   const summary={method:"MediaPipe Pose Landmarker",confidence:"Basic landmark visibility threshold passed",shoulderToHipRatio:hip?Number((shoulder/hip).toFixed(2)):null,shoulderWidthRelative:Number(shoulder.toFixed(3)),hipWidthRelative:Number(hip.toFixed(3)),torsoToHipRelative:Number((torso/hip).toFixed(2)),limitations:"2D image-relative pose landmarks only. Not centimetre measurements, a clinical assessment, or a reliable clothing-size prediction."};
   setResult(summary);onResult?.(summary);
  }catch(e){setError(e instanceof Error?e.message:"Could not analyse this image.")}
  finally{setBusy(false)}
 }
 return <section className="panel"><h3>AI-assisted proportion estimate</h3><p className="muted">Analyses the full-body photo already uploaded in step 1. Pose detection runs locally in your browser; the image is not sent to StyleOS APIs.</p><button className="primary" disabled={busy||!imageData} onClick={analyze}>{busy?"Analysing pose…":"Analyse my uploaded full-body photo"}</button>{error&&<div className="notice">{error}</div>}{result&&<div className="notice"><strong>Pose landmarks detected</strong><p>Shoulder-to-hip image ratio: {result.shoulderToHipRatio??"Unavailable"}</p><small>{result.limitations}</small></div>}</section>
}