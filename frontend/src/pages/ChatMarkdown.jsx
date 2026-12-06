import { Fragment } from "react";

// Render text as React nodes, never as raw HTML. Common Markdown subset; no npm dependency.
function inline(text) {
    return String(text).split(/(\[[^\]\n]+\]\(https?:\/\/[^\s)]+\)|`[^`\n]+`|\*\*[^*\n]+\*\*|\*[^*\n]+\*|https?:\/\/[^\s<>]+)/g).map((part, i) => {
        const link = part.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/);
        if (link) return <a key={i} href={link[2]} target="_blank" rel="noopener noreferrer">{link[1]}</a>;
        if (/^https?:\/\//.test(part)) return <a key={i} href={part} target="_blank" rel="noopener noreferrer">{part}</a>;
        if (part.startsWith("`") && part.endsWith("`")) return <code key={i}>{part.slice(1, -1)}</code>;
        if (part.startsWith("**") && part.endsWith("**")) return <strong key={i}>{inline(part.slice(2, -2))}</strong>;
        if (part.startsWith("*") && part.endsWith("*") && part.length > 2) return <em key={i}>{inline(part.slice(1, -1))}</em>;
        return <Fragment key={i}>{part}</Fragment>;
    });
}
const cells = line => line.trim().replace(/^\||\|$/g, "").split("|").map(x => x.trim());
const divider = line => /^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$/.test(line || "");

export default function ChatMarkdown({ content }) {
    const lines = String(content || "").replace(/\r\n/g, "\n").split("\n");
    const output = [];
    for (let i = 0; i < lines.length;) {
        const line = lines[i], key = i;
        if (!line.trim()) { i++; continue; }
        if (/^\s*```/.test(line)) {
            const language = line.trim().slice(3).trim();
            const block = []; i++;
            while (i < lines.length && !/^\s*```/.test(lines[i])) block.push(lines[i++]);
            if (i < lines.length) i++;
            output.push(<div className="chat-code" key={key}>{language && <span>{language}</span>}<pre><code>{block.join("\n")}</code></pre></div>);
            continue;
        }
        if (line.includes("|") && divider(lines[i+1])) {
            const header = cells(line), rows = []; i += 2;
            while (i < lines.length && lines[i].includes("|") && lines[i].trim()) rows.push(cells(lines[i++]));
            output.push(<div className="chat-table-wrap" key={key}><table><thead><tr>{header.map((cell,j) => <th key={j}>{inline(cell)}</th>)}</tr></thead><tbody>{rows.map((row,j) => <tr key={j}>{header.map((_,k) => <td key={k}>{inline(row[k] || "")}</td>)}</tr>)}</tbody></table></div>);
            continue;
        }
        const heading = line.match(/^\s*(#{1,6})\s+(.+)/);
        if (heading) { const H = `h${Math.min(6, heading[1].length+2)}`; output.push(<H key={key}>{inline(heading[2])}</H>); i++; continue; }
        const list = line.match(/^\s*([-+*]|\d+[.)])\s+(.+)/);
        if (list) {
            const ordered = /^\d/.test(list[1]), items = [];
            const re = ordered ? /^\s*\d+[.)]\s+(.+)/ : /^\s*[-+*]\s+(.+)/;
            while (i < lines.length && re.test(lines[i])) items.push(lines[i++].match(re)[1]);
            const Tag = ordered ? "ol" : "ul";
            output.push(<Tag key={key} start={ordered ? Number.parseInt(list[1],10) : undefined}>{items.map((item,j) => <li key={j}>{inline(item)}</li>)}</Tag>);
            continue;
        }
        if (/^\s*([-*_])\1\1+\s*$/.test(line)) output.push(<hr key={key}/>);
        else output.push(<p key={key}>{inline(line)}</p>);
        i++;
    }
    return <div className="chat-markdown">{output}</div>;
}
