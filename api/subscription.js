export default async function handler(req, res) {
  try {
    const upstream = await fetch(
      "https://raw.githubusercontent.com/e6asos/VETMA-VPN/main/subscriptions/vetma.json",
      { headers: { "accept": "application/json" } }
    );

    if (!upstream.ok) {
      return res.status(502).json({ error: "Subscription source unavailable" });
    }

    const body = await upstream.text();
    // Validate the upstream payload before returning it to Happ.
    JSON.parse(body);

    res.setHeader("Content-Type", "application/json; charset=utf-8");
    res.setHeader("profile-title", "VETMA VPN");
    res.setHeader("profile-update-interval", "1");
    res.setHeader("support-url", "https://t.me/amvkm");
    res.setHeader("profile-web-page-url", "https://t.me/amvkm");
    res.setHeader("Cache-Control", "public, max-age=60, s-maxage=60");
    return res.status(200).send(body);
  } catch (error) {
    return res.status(502).json({ error: "Invalid subscription response" });
  }
}
