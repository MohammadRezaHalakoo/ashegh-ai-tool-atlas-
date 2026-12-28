import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import type {StudioSummary,Tool,SourceRow,SourceEvidence} from '../components/DiscoveryStudio';
export function discoverySummary():StudioSummary{
 const read=(file:string)=>JSON.parse(readFileSync(resolve(process.cwd(),file),'utf8'));
 const rows=read('data/public_examples.json').items as SourceRow[];
 const metadata=read('data/discovery_studio_evidence.json').items as SourceEvidence[];
 const map=new Map(metadata.map(e=>[e.id,e]));
 if(new Set(rows.map(r=>r.id.toLowerCase())).size!==rows.length||map.size!==rows.length||rows.some(r=>!map.has(r.id)))throw Error('Studio public-only manifest mismatch');
 const wanted=['github:openai/whisper','github:qdrant/qdrant','github:langchain-ai/langchain','github:vllm-project/vllm','github:microsoft/playwright','github:modelcontextprotocol/servers'];
 const featured=wanted.flatMap(id=>{const row=rows.find(r=>r.id===id);return row?[{...row,...map.get(id)!,profile:'tools/'+row.id.slice(7).replace('/','--').toLowerCase()+'.html'} as Tool]:[]});
 const cfg=read('bootstrap/config.json');if(cfg.private!==false)throw Error('Bootstrap not public');
 const blueprints=cfg.projectBlueprints.map((b:any)=>({id:b.id,title:b.title,profiles:b.profiles,stack:b.stack,acceptance:b.mvp.acceptance.length}));
 return {total:rows.length,categories:[...new Set(rows.map(r=>r.category))].sort(),featured,blueprints}
}
