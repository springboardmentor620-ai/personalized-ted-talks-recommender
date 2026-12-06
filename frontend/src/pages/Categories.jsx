import { useEffect, useState } from 'react';
import api from '../services/api';
import { browseTalks } from '../services/discovery';
import { CategoryTile } from '../components/CategoryArt';
import TalkCard from './TalkCard';
import './Categories.css';

const SORTS = [['popular','Most viewed'],['least_viewed','Least viewed'],['newest','Newest first'],['oldest','Oldest first'],['shortest','Shortest first'],['longest','Longest first'],['title','Title A–Z']];
const getName = category => typeof category === 'string' ? category : category.name || category.category || '';
export default function Categories({onVideoSelect,selectedCategory}) {
    const [categories,setCategories]=useState([]);
    const [category,setCategory]=useState(selectedCategory || '');
    const [sort,setSort]=useState('popular');
    const [limit,setLimit]=useState(12);
    const [draft,setDraft]=useState('');
    const [q,setQ]=useState('');
    const [page,setPage]=useState(0);
    const [data,setData]=useState({talks:[],total_talks:0});
    const [loading,setLoading]=useState(true);
    const [error,setError]=useState('');
    const [categoryError,setCategoryError]=useState('');
    const [retry,setRetry]=useState(0);
    const [categoryRetry,setCategoryRetry]=useState(0);
    useEffect(()=>{setCategory(selectedCategory || '');setPage(0);},[selectedCategory]);
    useEffect(()=>{let active=true;setCategoryError('');api.getCategories().then(result=>{if(active)setCategories(Array.isArray(result)?result:result.categories || []);}).catch(e=>{if(active)setCategoryError(e.message);});return()=>{active=false;};},[categoryRetry]);
    useEffect(()=>{const timer=setTimeout(()=>{setQ(draft.trim());setPage(0);},300);return()=>clearTimeout(timer);},[draft]);
    useEffect(()=>{const abort=new AbortController();setLoading(true);setError('');
        browseTalks({category,q,sort,limit,offset:page*limit},abort.signal).then(result=>{if(!abort.signal.aborted)setData(result);}).catch(e=>{if(!abort.signal.aborted)setError(e.message);}).finally(()=>{if(!abort.signal.aborted)setLoading(false);});
        return()=>abort.abort();
    },[category,q,sort,limit,page,retry]);
    function select(name){setCategory(name);setPage(0);}
    function reset(){setSort('popular');setLimit(12);setDraft('');setQ('');setPage(0);}
    const total=data.total_talks || 0;
    const talks=Array.isArray(data.talks)?data.talks:[];
    return <section className="categories-page">
        <header className="categories-header"><span>EXPLORE TED IDEAS</span><h1>Discover by Category</h1><p>Choose a topic, then adjust your video filters.</p></header>
        {categoryError && <div className="ted-notice" role="alert">{categoryError} <button onClick={()=>setCategoryRetry(v=>v+1)}>Retry</button></div>}
        <div className="ted-topic-grid ted-category-picker"><CategoryTile name="All talks" selected={!category} onClick={()=>select('')}/>{categories.filter(getName).map(item=><CategoryTile key={getName(item)} name={getName(item)} count={typeof item==='object'?item.total_talks ?? item.count:undefined} selected={category===getName(item)} onClick={()=>select(getName(item))}/>)}</div>
        <section className="category-videos">
            <h2>{category || 'All TED Talks'}</h2>
            <div className="ted-filter-bar" aria-label="Video filters">
                <label className="ted-filter-search">Find a video<input type="search" placeholder="Title, speaker, topic…" value={draft} maxLength={200} onChange={e=>setDraft(e.target.value)}/></label>
                <label>Sort by<select value={sort} onChange={e=>{setSort(e.target.value);setPage(0);}}>{SORTS.map(([value,label])=><option key={value} value={value}>{label}</option>)}</select></label>
                <label className="ted-filter-range">Videos per page <strong>{limit}</strong><input aria-label="Videos per page" type="range" min="6" max="60" step="6" value={limit} onChange={e=>{setLimit(Number(e.target.value));setPage(0);}}/><span className="ted-range-ends"><span>6</span><span>60</span></span></label>
                <button type="button" className="ted-filter-reset" onClick={reset}>Reset filters</button>
            </div>
            {loading ? <p role="status">Loading videos…</p> : error ? <div className="ted-notice" role="alert">{error} <button onClick={()=>setRetry(v=>v+1)}>Retry</button></div> : <>
                <p className="ted-filter-count" role="status">{total?`Showing ${page*limit+1}–${page*limit+talks.length} of ${total.toLocaleString()} videos`:'No videos match these filters.'} · {SORTS.find(x=>x[0]===sort)?.[1]}</p>
                <div className="ted-card-grid" key={`${category}:${q}:${sort}:${page}:${limit}`}>{talks.map((talk,i)=><TalkCard key={`${talk.Link || talk.title}:${i}`} talk={talk} onVideoSelect={onVideoSelect}/>)}</div>
                {total>limit && <nav className="ted-filter-pagination" aria-label="Video pages"><button disabled={page===0} onClick={()=>setPage(p=>Math.max(0,p-1))}>← Previous</button><span>Page {page+1} of {Math.ceil(total/limit)}</span><button disabled={(page+1)*limit>=total} onClick={()=>setPage(p=>p+1)}>Next →</button></nav>}
            </>}
        </section>
    </section>;
}
