'use strict';
const API_SCOPE='SCENARIO_ONLY_HISTORICAL_OR_SOURCE_DOCUMENTED_TOKEN_TARIFF';
function validPrice(p){return p&&['input','output'].every(k=>typeof p[k]==='number'&&Number.isFinite(p[k])&&p[k]>=0)}
function scenarioPrice(model,inputs,outputs){
 if(!model||typeof model.price_source!=='string'||!model.price_source.startsWith('https://')||model.evidence!=='OFFICIAL_DOCUMENTATION'||!validPrice(model.price_usd_per_million)||!['FREE_PLAN','FREE_VARIANTS','FREE_ALLOCATION','PROMOTIONAL_FREE'].includes(model.access)||!model.input_modalities?.includes('text'))return null;
 if(![inputs,outputs].every(n=>Number.isSafeInteger(n)&&n>=0&&n<=1000000000))return null;
 return {id:model.id,amount:(inputs*model.price_usd_per_million.input+outputs*model.price_usd_per_million.output)/1000000,unit:'USD',scope:API_SCOPE,source:model.price_source,source_date:model.price_rechecked_on||model.last_checked||null,entitlement:'UNVERIFIED',runtime:'NOT_RUN'};
}
function scenarioRows(models,selected,inputs,outputs){
 const ids=new Set(selected); return models.filter(m=>ids.has(m.id)).map(m=>({model:m,result:scenarioPrice(m,inputs,outputs)}));
}
if(typeof module!=='undefined')module.exports={validPrice,scenarioPrice,scenarioRows};
