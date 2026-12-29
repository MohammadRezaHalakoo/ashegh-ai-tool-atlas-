import type {Source} from './guide';
export const BASE='/ashegh-ai-tool-atlas-/';
const route=(id:string,en:string,fa:string,detailEn:string,detailFa:string,tags:string[],path:string):Source=>({id,title:{en,fa},detail:{en:detailEn,fa:detailFa},tags,href:BASE+path});
export const routes:Source[]=[
 route('route:catalogue','Public tool catalogue','کاتالوگ ابزارها','Search public tools and filter by category, licence, evidence and status. A reference does not mean installed or operational.','در فهرست عمومی بر اساس نام، دسته، مجوز، شواهد و وضعیت جستجو کنید؛ مرجع بودن به معنی نصب یا اجرای ابزار نیست.',['catalogue','کاتالوگ','فهرست ابزارها','جستجوی ابزار'],'tools/'),
 route('route:compare','Compare Studio','مقایسه ابزارها','Compare catalogue references and inspect their source evidence; the guide does not invent performance rankings.','ابزارهای عمومی و شواهدشان را مقایسه کنید؛ راهنما رتبه یا بنچمارک ساختگی ارائه نمی‌دهد.',['compare','مقایسه'],'compare/'),
 route('route:bootstrap','Project Bootstrap','ساخت پروژه','Explore project blueprints, prerequisites and security checks. Installation is not automatic.','نقشه‌های پروژه، پیش‌نیازها و کنترل‌های امنیتی را بررسی کنید؛ نصب خودکار انجام نمی‌شود.',['bootstrap','بوت استرپ','ساخت پروژه','معماری پروژه'],'project-bootstrap/'),
 route('route:graph','Knowledge graph','گراف دانش','Explore documented relationships and source evidence in the ecosystem graph.','روابط مستند و شواهد منبع را در گراف اکوسیستم مرور کنید.',['knowledge graph','گراف دانش','نقشه ارتباطات'],'ecosystem/graph/'),
 route('route:ecosystem','Ecosystem','اکوسیستم','Browse the public categories, learning and engineering areas.','دسته‌ها و حوزه‌های آموزشی و مهندسی عمومی را مرور کنید.',['ecosystem','اکوسیستم'],'ecosystem/'),
 route('route:api','Free AI Model & API Atlas','مدل و API رایگان','Explore documented provider and model references. Availability, pricing, commercial terms and runtime require verification.','منابع مدل و API را بررسی کنید؛ دسترسی، قیمت، حقوق تجاری و اجرا نیاز به تأیید جداگانه دارند.',['free ai api','free api','api رایگان','مدل رایگان'],'free-ai-api/'),
 route('route:topics','Topic guides','راهنمای موضوعات','Read the public topic guides and their linked references.','راهنماهای موضوعی عمومی و پیوند منابعشان را بخوانید.',['topic guides','راهنمای موضوعات','آموزش موضوعی'],'ecosystem/topics/'),
 route('route:freshness','Freshness & evidence','تازگی منابع و شواهد','Inspect source freshness and review state, distinct from runtime acceptance.','تاریخ بررسی و وضعیت شواهد را ببینید؛ پذیرش اجرایی جداست.',['freshness','تازگی منابع','وضعیت شواهد'],'ecosystem/freshness/'),
 route('route:semantic','Semantic discovery','جستجوی معنایی','Use the public semantic search interface to explore relevant sources.','از جستجوی معنایی عمومی برای یافتن منابع مرتبط استفاده کنید.',['semantic search','جستجوی معنایی'],'semantic/')
];
export function mapCatalogue(payload:unknown):Source[]{
 if(!payload||typeof payload!=='object'||!('items' in payload)||!Array.isArray(payload.items)||payload.items.length>10000)throw Error('Invalid public catalogue');
 const ids=new Set<string>();
 return payload.items.map((row:unknown)=>{
  if(!row||typeof row!=='object')throw Error('Invalid row');
  const r=row as Record<string,unknown>, {id,name,description,category}=r;
  if(typeof id!=='string'||!/^github:[a-z0-9._-]+\/[a-z0-9._-]+$/i.test(id)||typeof name!=='string'||!name.trim()||typeof category!=='string')throw Error('Invalid public source identity');
  if(ids.has(id.toLowerCase()))throw Error('Duplicate public source');ids.add(id.toLowerCase());
  const repo=id.slice(7), desc=typeof description==='string'&&description.trim()?description:'No description recorded; see public source profile.';
  const tags=[name,repo,repo.split('/')[1]].filter(s=>s.trim().length>=3);
  return {id,title:{en:name,fa:name},detail:{en:desc+' Public catalogue reference; runtime and installation are not established by this guide.',fa:'مرجع عمومی اطلس در دسته «'+category+'». شرح منبع (انگلیسی): '+desc+'؛ وضعیت نصب و اجرای واقعی از این راهنما احراز نمی‌شود.'},tags:[...new Set(tags)],href:BASE+'tools/'+repo.replace('/','--').toLowerCase()+'.html'};
 });
}
