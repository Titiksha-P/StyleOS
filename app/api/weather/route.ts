import { NextRequest, NextResponse } from "next/server";
export const runtime="nodejs";
export async function GET(req:NextRequest){
 const place=req.nextUrl.searchParams.get("location")?.trim();
 if(!place)return NextResponse.json({error:"location is required"}, {status:400});
 try{
  const geo=await fetch("https://geocoding-api.open-meteo.com/v1/search?"+new URLSearchParams({name:place,count:"1",language:"en",format:"json"}),{next:{revalidate:1800}});
  if(!geo.ok)throw new Error("Weather geocoding unavailable");
  const g=await geo.json();const hit=g.results?.[0];if(!hit)return NextResponse.json({error:"Location not found"}, {status:404});
  const url="https://api.open-meteo.com/v1/forecast?"+new URLSearchParams({latitude:String(hit.latitude),longitude:String(hit.longitude),current:"temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,showers,weather_code,wind_speed_10m",hourly:"temperature_2m,precipitation_probability,precipitation,weather_code,wind_speed_10m",daily:"weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",timezone:"auto",forecast_days:"2"});
  const response=await fetch(url,{next:{revalidate:900}});if(!response.ok)throw new Error("Forecast provider unavailable");
  return NextResponse.json({location:{name:hit.name,admin1:hit.admin1,country:hit.country,latitude:hit.latitude,longitude:hit.longitude},...(await response.json()),provider:"Open-Meteo",fetchedAt:new Date().toISOString()});
 }catch(e){return NextResponse.json({error:e instanceof Error?e.message:"Weather unavailable"}, {status:502})}
}