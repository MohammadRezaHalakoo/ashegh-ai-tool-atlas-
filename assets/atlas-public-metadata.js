/* Public repository snapshots: fail closed on identity or timestamp mismatch. */
(function(root){
  'use strict';
  function date(value){
    return typeof value==='string' && value.length<=40 && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(value) && Number.isFinite(Date.parse(value)) ? value : null;
  }
  function index(catalogue,snapshots){
    const out=new Map(), first=new Map();
    for(const row of Array.isArray(snapshots)?snapshots:[]){if(row&&typeof row.id==='string'&&!first.has(row.id))first.set(row.id,row)}
    for(const item of catalogue){
      if(!item||typeof item.id!=='string'||!/^github:[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(item.id))continue;
      const expected='https://github.com/'+item.id.slice(7).toLowerCase(),row=first.get(item.id);
      if(!row||typeof row.canonical_url!=='string'||row.canonical_url.replace(/\/+$/,'').toLowerCase()!==expected||!date(row.checked_at))continue;
      const license=typeof row.license_spdx==='string'&&/^[A-Za-z0-9.+-]{1,45}$/.test(row.license_spdx)&&!['UNKNOWN','NOASSERTION','NONE'].includes(row.license_spdx.toUpperCase())?row.license_spdx:'UNKNOWN';
      out.set(item.id,{id:item.id,canonical_url:row.canonical_url,checked_at:row.checked_at,license_spdx:license,archived:typeof row.archived==='boolean'?row.archived:null,last_push:date(row.last_push),stars:Number.isSafeInteger(row.stars)&&row.stars>=0?row.stars:null,review_status:row.review_status==='METADATA_ONLY_NOT_AUDITED'?row.review_status:undefined});
    }
    return out;
  }
  const api={index};if(typeof module==='object'&&module.exports)module.exports=api;else root.AtlasPublicMetadata=api;
})(globalThis);
