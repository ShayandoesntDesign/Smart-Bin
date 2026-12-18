# KailaBD frontend

React + Vite + TypeScript frontend root. The reusable design system lives in
`src/design-system/` and is intentionally independent of website routing/content so
Stage 2's admin dashboard can import the same components. Static Stage 1 website
content is in `src/App.tsx`; it contains explicit `[PLACEHOLDER COPY]` markers where
verified KailaBD content is unavailable.

Commands:

```text
npm install
npm run dev
npm run build
npm test
npx playwright test
```

The public site uses hash routes for static hosting compatibility. Set
`VITE_API_BASE_URL` only when a verified local or approved backend is available;
the app does not invent a production URL. Contact validation is local-only until
an approved delivery service is configured. The Vercel/FastAPI persistence and
process-state compatibility question remains an open blocker; frontend build
success does not establish production backend readiness.

Playwright browser installation is environment-dependent. If the local browser
download cannot complete, the Vitest component suite and production build remain
independently runnable.

For this Windows development environment, see
`docs/operations/LOCAL_DEVELOPMENT.md` for the `E:`-based npm and Playwright
cache configuration.
