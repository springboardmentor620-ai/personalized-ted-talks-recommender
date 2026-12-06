import { useId } from "react";
import "./CategoryMedia.css";

// Original vector illustrations; no network images or fabricated video previews.
export function topicStyle(name) {
    const n = String(name || "").toLowerCase();
    if (/machine learning|artificial intelligence|\bai\b/.test(n)) return "ai";
    if (/finance|economics|business/.test(n)) return "finance";
    if (/science|research/.test(n)) return "science";
    if (/health|medicine/.test(n)) return "health";
    if (/psychology|behavior|behaviour/.test(n)) return "mind";
    if (/education|learning/.test(n)) return "education";
    if (/environment|climate/.test(n)) return "nature";
    if (/society|culture/.test(n)) return "society";
    if (/technology|innovation/.test(n)) return "tech";
    if (/art|creativity|design/.test(n)) return "art";
    if (/popular|all talks/.test(n)) return "popular";
    return "other";
}

const shapes = {
    ai: <><rect x="-23" y="-23" width="46" height="46" rx="9"/><rect x="-10" y="-10" width="20" height="20" rx="4"/><path d="M-15 -23v-12 M0 -23v-12 M15 -23v-12 M-15 23v12 M0 23v12 M15 23v12 M-23 -15h-12 M-23 0h-12 M-23 15h-12 M23 -15h12 M23 0h12 M23 15h12"/></>,
    finance: <><path d="M-34 32h68 M-30 24V8h12v16 M-6 24V-5H6v29 M18 24v-42h12v42 M-31 -8 -9 -21 4 -13 31 -36 M18 -36h13v13"/></>,
    science: <><ellipse rx="38" ry="14"/><ellipse rx="38" ry="14" transform="rotate(60)"/><ellipse rx="38" ry="14" transform="rotate(-60)"/><circle r="5" fill="currentColor"/></>,
    health: <><path d="M0 34C-7 27-36 8-36-11c0-21 25-27 36-8 11-19 36-13 36 8C36 8 7 27 0 34Z"/><path d="M-28 2h17l6-13 9 24 8-11h16"/></>,
    mind: <><path d="M-5 30h-12v-15l-9-5 6-12v-6a29 29 0 0 1 58 0c0 16-12 20-12 38H-5Z"/><path d="M-6 -8 6 -17 18 -8 12 6 0 11 -6 -8 M6 -17 12 6 M-6 -8 18 -8"/><circle cx="6" cy="-17" r="3"/><circle cx="12" cy="6" r="3"/></>,
    education: <><path d="M0-24C-12-34-26-34-38-28V25c15-6 28-4 38 6 10-10 23-12 38-6v-53C26-34 12-34 0-24Z M0-24v55 M-28-15c8-1 14 1 20 5 M8-10c6-4 12-6 20-5 M-28 0c8-1 14 1 20 5 M8 5c6-4 12-6 20-5"/></>,
    nature: <><circle r="35"/><path d="M0-35C-20-20-20 20 0 35 M0-35C20-20 20 20 0 35 M-35 0h70 M-29-20h58 M-29 20h58"/><path d="M6 29C2 5 16-14 38-16 40 5 27 24 6 29Z" fill="#0c3130"/><path d="M6 29 25 4"/></>,
    society: <><circle cy="-20" r="11"/><circle cx="-29" cy="-9" r="9"/><circle cx="29" cy="-9" r="9"/><path d="M-19 29V16a19 19 0 0 1 38 0v13Z M-24 9a15 15 0 0 0-20 14v6h20 M24 9a15 15 0 0 1 20 14v6H24"/></>,
    tech: <><rect x="-39" y="-30" width="78" height="50" rx="6"/><path d="M-47 30h94l-9-10h-76Z M-9-17-21-5-9 7 M9-17 21-5 9 7 M3-21-3 11"/></>,
    art: <><path d="M0-34c-23 0-38 15-38 35 0 20 17 34 35 34 13 0 6-15 18-15 15 0 23-10 23-21C38-21 20-34 0-34Z"/><circle cx="-17" cy="-17" r="5"/><circle cx="5" cy="-22" r="5"/><circle cx="23" cy="-7" r="5"/><circle cx="-23" cy="6" r="5"/></>,
    popular: <><path d="m0-37 11 23 26 4-19 19 5 27L0 23l-23 13 5-27-19-19 26-4Z"/><path d="M-43-26l-6-6 M43-26l6-6 M-47 18l-7 2 M47 18l7 2"/></>,
    other: <><path d="M0-36 12-12 36 0 12 12 0 36-12 12-36 0-12-12Z M29-36v16 M21-28h16 M-32 20v14 M-39 27h14"/></>,
};
export function CategoryArt({ name }) {
    const theme = topicStyle(name);
    const gradient = `art-${useId().replace(/[^a-zA-Z0-9_-]/g, "")}`;
    return <div className={`ted-topic-art theme-${theme}`} aria-hidden="true">
        <svg viewBox="0 0 300 150" preserveAspectRatio="xMidYMid slice" focusable="false">
            <defs><linearGradient id={gradient} x1="0" y1="0" x2="1" y2="1"><stop stopColor="currentColor" stopOpacity=".65"/><stop offset="1" stopColor="currentColor" stopOpacity=".10"/></linearGradient></defs><ellipse cx="215" cy="125" rx="48" ry="10" fill="#050918" opacity=".5"/><circle cx="215" cy="72" r="58" fill={`url(#${gradient})`} opacity=".38"/>
            <g className="ted-art-symbol"><g transform="translate(216 74)" fill={`url(#${gradient})`} stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">{shapes[theme]}</g></g>
            <g className="ted-art-sparks" fill="currentColor"><circle cx="152" cy="22" r="2.5"/><circle cx="270" cy="122" r="3"/><circle cx="289" cy="31" r="2"/><circle cx="139" cy="107" r="1.5"/><path d="m272 18 2 6 6 2-6 2-2 6-2-6-6-2 6-2Z"/></g>
        </svg>
    </div>;
}
export function CategoryTile({name,count,selected,onClick}) {
    return <button type="button" className={`ted-topic-tile${selected ? " is-selected" : ""}`} aria-pressed={selected} onClick={onClick}>
        <CategoryArt name={name}/><span className="ted-topic-text"><strong>{name}</strong><small>{count != null ? `${count} talks` : "Explore talks"}</small></span><span className="ted-topic-arrow" aria-hidden="true">↗</span>
    </button>;
}
