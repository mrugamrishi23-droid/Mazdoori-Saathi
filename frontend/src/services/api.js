const BASE=import.meta.env.VITE_API_URL||"";
async function req(path,opts={}){const r=await fetch(`${BASE}/api${path}`,{headers:{"Content-Type":"application/json",...(opts.headers||{})},...opts});const d=await r.json();if(!r.ok)throw new Error(d.detail||"Request failed");return d}
export const api={parse:(text,language)=>req("/ai/understand",{method:"POST",body:JSON.stringify({text,language})}),save:x=>req("/records",{method:"POST",body:JSON.stringify(x)}),records:(period)=>req("/records"),summary:(period="all")=>req(`/summary?period=${period}`),monthly:()=>req("/reports/monthly")};
