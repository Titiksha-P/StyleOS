import {NextRequest,NextResponse} from "next/server";
export const runtime="nodejs";
export async function GET(req:NextRequest){
 const q=req.nextUrl.searchParams.get("q")?.trim();if(!q)return NextResponse.json({error:"Search query is required"},{status:400});
 const key=process.env.SERPAPI_API_KEY;if(!key)return NextResponse.json({error:"Product search is not configured. Add SERPAPI_API_KEY in Vercel environment variables."},{status:503});
 try{
  const params=new URLSearchParams({engine:"google_shopping",q,api_key:key,gl:"in",hl:"en",num:"20"});
  const response=await fetch("https://serpapi.com/search.json?"+params,{next:{revalidate:900}});const data=await response.json();
  if(!response.ok)return NextResponse.json({error:data.error||"Shopping search failed"},{status:502});
  const products=(data.shopping_results||[]).map((p:any)=>({title:p.title,price:p.price,extractedPrice:p.extracted_price,currency:"INR",merchant:p.source,productUrl:p.product_link||p.link,image:p.thumbnail,rating:p.rating,reviews:p.reviews,delivery:p.delivery,source:"Google Shopping via SerpApi",lastChecked:new Date().toISOString()})).filter((p:any)=>p.title&&p.productUrl);
  return NextResponse.json({query:q,products,lowestPrice:products.filter((p:any)=>typeof p.extractedPrice==="number").sort((a:any,b:any)=>a.extractedPrice-b.extractedPrice)[0]||null,provider:"Google Shopping via SerpApi",disclaimer:"Prices and availability can change. Merchant, listing and product quality have not been independently audited by StyleOS.",fetchedAt:new Date().toISOString()});
 }catch{return NextResponse.json({error:"Shopping provider unavailable"},{status:502})}
}