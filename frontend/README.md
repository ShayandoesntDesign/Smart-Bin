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

Playwright browser installation is environment-dependent. If the local browser
download cannot complete, the Vitest component suite and production build remain
independently runnable.
