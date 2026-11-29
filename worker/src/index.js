const UPSTREAM = "https://raw.githubusercontent.com/e6asos/VETMA-VPN/main/subscriptions/vetma.json";

export default {
  async fetch(request) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: {
          "Access-Control-Allow-Origin": "*",
          "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
          "Access-Control-Allow-Headers": "*",
          "Access-Control-Max-Age": "86400"
        }
      });
    }

    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405, headers: { Allow: "GET, HEAD, OPTIONS" } });
    }

    const upstream = await fetch(UPSTREAM, {
      method: request.method,
      headers: { Accept: "application/json" },
      cf: { cacheTtl: 60, cacheEverything: true }
    });

    if (!upstream.ok) {
      return new Response("Subscription source unavailable", {
        status: 502,
        headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" }
      });
    }

    const headers = new Headers(upstream.headers);
    headers.set("Content-Type", "application/json; charset=utf-8");
    headers.set("profile-title", "VETMA VPN");
    headers.set("profile-update-interval", "1");
    headers.set("support-url", "https://t.me/amvkm");
    headers.set("profile-web-page-url", "https://t.me/amvkm");
    headers.set("Access-Control-Allow-Origin", "*");
    headers.set("Cache-Control", "public, max-age=60");

    return new Response(request.method === "HEAD" ? null : upstream.body, {
      status: 200,
      headers
    });
  }
};
