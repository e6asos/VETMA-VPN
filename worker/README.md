# VETMA Happ subscription header proxy

This Worker is an isolated add-on. It does not modify or convert `subscriptions/vetma.json`.

It fetches the existing JSON subscription from the repository and forwards the response body unchanged, adding the Happ metadata headers:

- `profile-title: VETMA VPN`
- `support-url: https://t.me/amvkm`

## Deploy

1. Create a Cloudflare account and open Workers & Pages.
2. Create a Worker named `vetma-subscription`.
3. Paste the contents of `src/index.js` into the Worker editor and deploy.
4. Use the resulting `https://<worker-name>.<account>.workers.dev/` URL as the subscription URL in Happ.

The existing GitHub Raw subscription URL remains unchanged and continues to work independently.
