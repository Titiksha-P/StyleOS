export type Category = "Topwear"|"Bottomwear"|"One-piece"|"Outerwear"|"Ethnic"|"Formal"|"Footwear"|"Bag"|"Jewellery"|"Watch"|"Belt"|"Scarf"|"Hair accessory"|"Other accessory";
export type WardrobeItem = { id:string; name:string; category:Category; color:string; fabric:string; occasion:string[]; warmth:number; comfort:number; image:string; notes:string; createdAt:string };
export type Profile = { name:string; gender:string; height:number; silhouette:string; fit:string; style:string[]; bodyPhoto:string; bodyConsent:boolean; wardrobe:WardrobeItem[]; onboarded:boolean };
export type OccasionRequest = { occasion:string; eventType:string; dressCode:string; weather:string; startLocation:string; destination:string; travelMode:string; duration:string; priorities:string[]; notes:string };
export type Outfit = { title:string; mode:string; items:WardrobeItem[]; rationale:string; score:number; newIdeas:string[]; commute:string[]; event:string[]; returnTrip:string[]; carry:string[] };
