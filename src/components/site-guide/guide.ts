export type Language='fa'|'en';
export type Source={id:string;title:Record<Language,string>;detail:Record<Language,string>;tags:string[];href:string};
export type GuideReply={text:string;source?:Source;kind:'answer'|'abstain'};
export function normalize(q:string){return q.toLowerCase().normalize('NFKC').replace(/[يى]/g,'ی').replace(/ك/g,'ک').replace(/[\u064B-\u065F\u0670]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim()}
export function safeHref(href:string){return href.startsWith('#') || (href.startsWith('/')&&!href.startsWith('//')) || /^https:\/\//i.test(href)}
const followUp=/^(بیشتر|ادامه|جزئیات|توضیح بیشتر|more|details|tell me more|continue)$/;
export function answer(query:string,docs:Source[],language:Language, lastId?:string):GuideReply{
 const q=normalize(query);
 const fallback=language==='fa'?'در منابع همین سایت پاسخ مطمئنی پیدا نکردم. نام درس، ابزار یا صفحه را دقیق‌تر بگو.':'I could not find a supported answer in this site’s sources. Try the lesson, tool or page name.';
 if(!q)return {kind:'abstain',text:fallback};
 const eligible=docs.filter(d=>safeHref(d.href));
 if(followUp.test(q)){const d=eligible.find(s=>s.id===lastId);return d?{kind:'answer',source:d,text:d.detail[language]}:{kind:'abstain',text:fallback}}
 const score=eligible.map(d=>({d,n:d.tags.map(normalize).filter(Boolean).reduce((n,t)=>n+((' '+q+' ').includes(' '+t+' ')?t.split(' ').length*2:0),0)})).filter(x=>x.n>0).sort((a,b)=>b.n-a.n);
 if(!score.length||score[1]?.n===score[0].n)return {kind:'abstain',text:fallback};
 const d=score[0].d;return {kind:'answer',source:d,text:d.detail[language]};
}
