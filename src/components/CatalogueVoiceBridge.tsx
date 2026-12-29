import {useEffect,useState} from 'react';
import {createRoot} from 'react-dom/client';
import VoiceSearch from './VoiceSearch';

// Keep the existing catalogue search input and its input event. No new search engine.
function Bridge({input,listing}:{input:HTMLInputElement;listing:HTMLElement}){
 const [rtl,setRtl]=useState(document.documentElement.lang==='fa');
 const show=()=>!listing.hidden&&(!document.body.classList.contains('home-mode')||document.body.classList.contains('browse-only'));
 const [visible,setVisible]=useState(show);
 useEffect(()=>{
  const sync=()=>{setRtl(document.documentElement.lang==='fa');setVisible(show())};
  const observer=new MutationObserver(sync);observer.observe(document.documentElement,{attributes:true,attributeFilter:['lang']});observer.observe(document.body,{attributes:true,attributeFilter:['class']});observer.observe(listing,{attributes:true,attributeFilter:['hidden']});sync();return()=>observer.disconnect();
 },[listing]);
 if(!visible)return null;
 return <VoiceSearch rtl={rtl} panelId="catalogue-voice-panel" onTranscript={text=>{input.value=text.slice(0,180);input.dispatchEvent(new Event('input',{bubbles:true}));requestAnimationFrame(()=>input.focus())}}/>;
}
export function mountCatalogueVoice(listing:HTMLElement):void{
 const input=listing.querySelector<HTMLInputElement>('#filters input[name="q"]');
 if(!input||input.closest('.atlas-voice-row'))return;
 const field=input.parentElement;if(!field)return;
 const row=document.createElement('div');row.className='atlas-voice-row atlas-voice-classic';
 const mount=document.createElement('div');mount.className='atlas-voice-mount';
 field.insertBefore(row,input);row.append(input,mount);
 createRoot(mount).render(<Bridge input={input} listing={listing}/>);
}
