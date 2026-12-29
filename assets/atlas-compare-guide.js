/* Four public reference guides: existing catalogue source text and IDs, localized controls. */
(() => {
  'use strict';
  const page = document.querySelector('.compare-guide-page');
  const root = document.getElementById('items');
  if (!page || !root) return;
  const fa = document.documentElement.lang === 'fa';
  const tr = (en, persian) => fa ? persian : en;
  const lang = fa ? 'fa' : 'en';
  page.querySelector('header.top .nav')?.setAttribute('aria-label', tr('Site navigation', 'ناوبری سایت'));
  page.querySelector('.crumb')?.setAttribute('aria-label', tr('Breadcrumb', 'مسیر صفحه'));
  const criteria = page.querySelector('.guide-criteria');
  if (criteria && matchMedia('(max-width:680px)').matches) criteria.open = false;

  function localHref(href) {
    const url = new URL(href, location.href);
    if (url.origin === location.origin) url.searchParams.set('lang', lang);
    return url.href;
  }
  for (const link of page.querySelectorAll('a[href]')) {
    if (!link.getAttribute('href').startsWith('#')) link.href = localHref(link.href);
  }

  function showMessage(message, retry = false) {
    root.replaceChildren();
    const status = document.createElement('p');
    status.className = 'guide-list-status';
    status.textContent = message;
    root.append(status);
    if (retry) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'button reset guide-retry';
      button.textContent = tr('Retry', 'تلاش دوباره');
      button.addEventListener('click', load, {once:true});
      root.append(button);
    }
  }

  async function load() {
    showMessage(tr('Loading public source list…','در حال بارگیری فهرست منابع عمومی…'));
    root.setAttribute('aria-busy','true');
    try {
      const ids = JSON.parse(root.dataset.guideIds);
      const response = await fetch(root.dataset.manifest, {credentials:'same-origin'});
      if (!response.ok) throw new Error('Public list unavailable');
      const data = await response.json();
      const indexed = new Map(data.items.map(item => [item.id.toLowerCase(),item]));
      const fragment = document.createDocumentFragment();
      let count = 0;
      for (const id of ids) {
        const item = indexed.get(id);
        if (!item || !/^github:[a-z0-9_.-]+\/[a-z0-9_.-]+$/i.test(item.id)) continue;
        const source = new URL(item.url);
        if (source.protocol !== 'https:' || source.hostname !== 'github.com') continue;
        const article = document.createElement('article');
        article.className = 'card guide-source-card';
        const title = document.createElement('h3');
        const profile = document.createElement('a');
        profile.href = localHref('../tools/'+item.id.slice(7).replace('/','--').toLowerCase()+'.html');
        profile.textContent = item.name;
        profile.lang = 'en'; profile.dir = 'ltr';
        title.append(profile);
        const description = document.createElement('details');
        const summary = document.createElement('summary');
        summary.textContent = tr('Source description (English)','توضیح منبع (انگلیسی)');
        const p = document.createElement('p');
        p.textContent = item.description;
        p.lang = 'en'; p.dir = 'ltr';
        description.append(summary,p);
        const link = document.createElement('a');
        link.className = 'doclink'; link.href = source.href;
        link.target = '_blank'; link.rel = 'noopener noreferrer';
        link.textContent = tr('GitHub source ↗','منبع GitHub ↗');
        article.append(title,link,description);
        fragment.append(article);
        ++count;
      }
      if (!count) showMessage(tr('No reviewed public examples available.','نمونهٔ عمومی بررسی‌شده‌ای موجود نیست.'));
      else {
        const status = document.createElement('p');
        status.className = 'guide-list-status';
        status.textContent = tr(count+' public sources',count+' منبع عمومی');
        if (count < ids.length) status.textContent += tr(' · some entries unavailable',' · برخی موارد در دسترس نیستند');
        root.replaceChildren(status,fragment);
      }
    } catch (_) {
      showMessage(tr('Unable to load public data.','بارگیری دادهٔ عمومی ممکن نشد.'),true);
    } finally { root.setAttribute('aria-busy','false'); }
  }
  load();
})();
