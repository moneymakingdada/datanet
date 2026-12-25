# Datanetgh frontend

React, TypeScript, Vite and Tailwind v4, connected to the Django backend.

## Run
1. Start the backend: `python manage.py runserver` (port 8000).
2. In this folder:
```bash
npm install
npm run dev
```
Open http://localhost:5173. Only **active** bundles appear; activate them in the Django admin.

In the backend `.env`, keep `PAYSTACK_CALLBACK_URL=http://localhost:5173/payment/callback`.

## Catalog cards
`src/components/ui/cart-morph.tsx` is Forma UI's Cart Morph, adapted for bundles. It is already included,
so don't run `shadcn add` for it again: that would overwrite the changes.

## Production
`npm run build`, then serve `dist/`. Unknown paths must fall back to `index.html` (for
`/payment/callback`). If the API is on another domain, build with `VITE_API_URL=https://api.example.com/api`
and add the site to the backend's `CORS_ALLOWED_ORIGINS`.
