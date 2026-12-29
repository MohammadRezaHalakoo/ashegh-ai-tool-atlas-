import {useEffect,useRef,useState} from 'react';
import SiteGuide from './SiteGuide';
import {BASE,mapCatalogue,routes} from './atlas-guide-data';
import type {Language,Source} from './guide';
import './atlas-guide.css';
type Status='idle'|'loading'|'ready'|'error';
export default function AtlasSiteGuide(){
 const [language,setLanguage]=useState<Language>('en'),[docs,setDocs]=useState<Source[]>(routes),[status,setStatus]=useState<Status>('idle');
 const loaded=useRef(false);
 useEffect(()=>{const sync=()=>setLanguage(document.documentElement.lang==='fa'?'fa':'en');sync();const obs=new MutationObserver(sync);obs.observe(document.documentElement,{attributes:true,attributeFilter:['lang','dir']});return()=>obs.disconnect()},[]);
 async function loadPublicCatalogue(){
  if(loaded.current)return;loaded.current=true;setStatus('loading');
  try{const response=await fetch(BASE+'data/public_examples.json',{credentials:'omit',cache:'default'});if(!response.ok)throw Error('Public source unavailable');const publicTools=mapCatalogue(await response.json());setDocs([...routes,...publicTools]);setStatus('ready')}
  catch{loaded.current=false;setStatus('error')}
 }
 return <div className="atlas-guide-shell"><SiteGuide docs={docs} language={language} brand="Ashegh AI Tool Atlas" onOpen={loadPublicCatalogue} catalogueStatus={status}/></div>
}
