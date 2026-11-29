// workers.dev 舊網址 301 轉到正式網域 otshih.com；www 也一併轉到根網域；http 一律轉 https
// 例外：預覽網址（<版本或分支>-shih-yuting-website.j2hsi9123.workers.dev）直接顯示，
//       讓老闆用手機看「還沒上線的修改」；加 noindex，搜尋引擎不收錄
const CANONICAL_HOST = 'otshih.com';
const PREVIEW_HOST = /^[a-z0-9-]+-shih-yuting-website\.j2hsi9123\.workers\.dev$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (PREVIEW_HOST.test(url.hostname)) {
      const res = await env.ASSETS.fetch(request);
      const out = new Response(res.body, res);
      out.headers.set('X-Robots-Tag', 'noindex, nofollow');
      return out;
    }
    if (url.hostname !== CANONICAL_HOST || url.protocol !== 'https:') {
      url.hostname = CANONICAL_HOST;
      url.protocol = 'https:';
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
