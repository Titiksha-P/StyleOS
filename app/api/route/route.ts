import {NextRequest,NextResponse} from "next/server";
export const runtime="nodejs";
export async function POST(req:NextRequest){
 const key=process.env.GOOGLE_MAPS_API_KEY;
 if(!key)return NextResponse.json({error:"Google Maps is not configured. Add GOOGLE_MAPS_API_KEY in Vercel environment variables."},{status:503});
 const body=await req.json().catch(()=>null);const {origin,destination,travelMode="TRANSIT"}=body||{};
 if(!origin||!destination)return NextResponse.json({error:"origin and destination are required"},{status:400});
 const mode=String(travelMode).toUpperCase();
 if(!["DRIVE","WALK","BICYCLE","TRANSIT","TWO_WHEELER"].includes(mode))return NextResponse.json({error:"Unsupported travel mode"},{status:400});
 try{
  const response=await fetch("https://routes.googleapis.com/directions/v2:computeRoutes",{method:"POST",headers:{"Content-Type":"application/json","X-Goog-Api-Key":key,"X-Goog-FieldMask":"routes.duration,routes.distanceMeters,routes.polyline.encodedPolyline,routes.legs.steps.navigationInstruction,routes.legs.steps.distanceMeters,routes.legs.steps.staticDuration,routes.legs.steps.transitDetails"},body:JSON.stringify({origin:{address:origin},destination:{address:destination},travelMode:mode,...(mode==="DRIVE"?{routingPreference:"TRAFFIC_AWARE"}:{}),computeAlternativeRoutes:mode!=="TRANSIT",languageCode:"en-IN",units:"METRIC"})});
  const data=await response.json();if(!response.ok)return NextResponse.json({error:data.error?.message||"Google Routes request failed",provider:"Google Maps Platform"},{status:response.status});
  return NextResponse.json({routes:data.routes||[],provider:"Google Maps Platform",fetchedAt:new Date().toISOString()});
 }catch{return NextResponse.json({error:"Could not reach Google Routes"},{status:502})}
}