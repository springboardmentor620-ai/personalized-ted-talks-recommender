import { useContext, useId, useState, useEffect, useRef } from "react";
import { thumbnailFor } from "../services/discovery";
import { InlineVideoContext } from "../components/InlineVideoContext";
import TalkActions from "../components/TalkActions";

export function getTalkUrl(talk) {
    for (const value of [talk.Link, talk.link, talk.url]) {
        try {
            const url = new URL(value);
            if (url.protocol !== "https:" || !["ted.com", "www.ted.com", "embed.ted.com"].includes(url.hostname)) continue;
            const match = url.pathname.match(/^\/talks\/([a-zA-Z0-9_-]+)\/?$/);
            if (match) return {embed: `https://embed.ted.com/talks/${match[1]}?autoplay=1`, original: `https://www.ted.com/talks/${match[1]}`, slug: match[1]};
        } catch { /* Try another dataset field. */ }
    }
    return null;
}
function validImage(value) { try { const url=new URL(value); return ["http:","https:"].includes(url.protocol) ? url.href : ""; } catch { return ""; } }

export default function TalkCard({ talk, onVideoSelect, showReason = false }) {
    const title = talk.title || talk.talk_title || "TED Talk";
    const speaker = talk.speaker_name || talk.speaker || talk.main_speaker || "TED speaker";
    const category = String(talk.categories || talk.category || "TED Talks").split("|")[0].trim();
    const description = String(talk.about_talk || talk.description || "");
    const suppliedImage = validImage(talk.thumbnail_url || talk.thumbnail || talk.image_url || talk.image);
    const [fetched, setFetched] = useState({slug: "", image: "", done: false});
    const coverRef = useRef(null);
    const [failedImage, setFailedImage] = useState("");
    const id = useId();
    const playback = useContext(InlineVideoContext);
    const [localPlay, setLocalPlay] = useState(false);
    const urls = getTalkUrl(talk);
    const slug = urls?.slug || "";
    const image = suppliedImage && failedImage !== suppliedImage ? suppliedImage : (fetched.slug === slug ? validImage(fetched.image) : "");
    const resolved = fetched.slug === slug && fetched.done;
    useEffect(() => {
        if (!slug || (suppliedImage && failedImage !== suppliedImage) || resolved) return;
        let alive = true, observer;
        const load = () => {
            observer?.disconnect();
            thumbnailFor(slug).then(value => { if (alive) setFetched({slug, image: value || "", done: true}); });
        };
        if (coverRef.current && typeof IntersectionObserver !== "undefined") {
            observer = new IntersectionObserver(entries => { if (entries.some(e => e.isIntersecting)) load(); }, {rootMargin: "250px"});
            observer.observe(coverRef.current);
        } else load();
        return () => { alive=false; observer?.disconnect(); };
    }, [slug, suppliedImage, failedImage, resolved]);
    const playing = Boolean(urls && (playback ? playback.activeId === id : localPlay));
    const start = () => playback ? playback.start(id) : setLocalPlay(true);
    const stop = () => playback ? playback.stop(id) : setLocalPlay(false);
    const reasons = Array.isArray(talk.recommendation_reasons) ? talk.recommendation_reasons.filter(x => typeof x === "string") : [];
    return <article className={`ted-talk-card ted-inline-card${playing ? " is-playing" : ""}`}>
        {playing ? <div className="ted-inline-player"><iframe key={urls.embed} src={urls.embed} title={title} allow="autoplay; fullscreen; picture-in-picture; encrypted-media" allowFullScreen referrerPolicy="strict-origin-when-cross-origin"/><button type="button" className="ted-inline-stop" onClick={stop} aria-label={`Close video for ${title}`}>Close ×</button></div> :
            <button ref={coverRef} className="ted-talk-cover ted-inline-play" type="button" onClick={start} disabled={!urls} aria-label={urls ? `Play ${title} inside this card` : `No valid TED video for ${title}`}>
                {image && failedImage !== image ? <img src={image} alt="" loading="lazy" onError={() => setFailedImage(image)}/> : <span className="ted-preview-status">{!slug || resolved || failedImage === image && image ? "Preview unavailable" : "Loading real thumbnail…"}{urls && <small>Click play to watch</small>}</span>}
                <span className="ted-cover-category">{category}</span><span className="ted-cover-play" aria-hidden="true">{urls ? "▶" : "—"}</span>
            </button>}
        <div className="ted-talk-copy"><h3>{title}</h3><p className="ted-talk-speaker">{speaker}</p>{talk.views != null && <p className="ted-video-meta">{typeof talk.views === "number" ? talk.views.toLocaleString() : talk.views} views</p>}{description && <p className="ted-talk-description">{description}</p>}
            <div className="ted-inline-links">
                {urls ? <a href={urls.original} target="_blank" rel="noopener noreferrer">Watch on TED ↗</a> : <span>Video link unavailable</span>}
                {onVideoSelect && <button type="button" onClick={() => {stop();onVideoSelect({...talk, Link: urls?.original || talk.Link, link: urls?.original || talk.link});}}>Talk details</button>}
            </div>
            {playing && playback?.user && <TalkActions user={playback.user} talk={talk} onRecorded={playback.onRecorded}/>}
        </div>
        {showReason && reasons.length > 0 && <details className="ted-reason"><summary>Why this was recommended</summary><ul>{reasons.slice(0,4).map((reason,index)=><li key={index}>{reason}</li>)}</ul></details>}
    </article>;
}
