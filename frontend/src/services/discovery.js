const base = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
export async function browseTalks({category='', q='', sort='popular', limit=12, offset=0}, signal) {
    const params = new URLSearchParams({category,q,sort,limit:String(limit),offset:String(offset)});
    const response = await fetch(`${base}/talks/browse?${params}`, {signal});
    if (!response.ok) throw new Error(`Could not load videos (${response.status}). Check the updated backend.`);
    return response.json();
}
const cache = new Map();
let active=0;
const queue=[];
function drain(){while(active<3 && queue.length){active++;const run=queue.shift();run().finally(()=>{active--;drain();});}}
export function thumbnailFor(slug){
    if (!slug) return Promise.resolve(null);
    const existing=cache.get(slug);
    if(existing && existing.expires>Date.now()) return existing.promise;
    const item={expires:Date.now()+120000,promise:null};
    item.promise=new Promise(resolve=>{queue.push(async()=>{
        try{const response=await fetch(`${base}/talks/thumbnail/${encodeURIComponent(slug)}`,{signal:AbortSignal.timeout(30000)});
            if(!response.ok)throw new Error('Thumbnail unavailable');
            const data=await response.json(); const value=data.thumbnail_url || null;
            item.expires=Date.now()+(value?86400000:120000);resolve(value);
        }catch{resolve(null);}
    });drain();});
    cache.set(slug,item);return item.promise;
}
