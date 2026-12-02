# Frontend integration

Run Node commands in this directory. The Python repository root is not a shadcn application.
All changes, source and build output must stay inside `src/shop_bot`.

## Kokonut UI

Registry: `@kokonutui` → `https://kokonutui.com/r/{name}.json`.
Before adding an interactive component, inspect https://kokonutui.com/llms.txt.
Install with `npx shadcn@latest add @kokonutui/<name>` and edit the installed project code in place.
Preserve the vendor attribution and MIT license.

## Bklit

Registry: `@bklit` → `https://ui.bklit.com/r/{name}.json`.
Use real backend data for charts. Do not invent illustrative revenue or device activity.
The host pages use Tailwind 3. Do not inject a global CSS reset or migrate their CSS to Tailwind 4.

## Runtime contract

- `npm ci`, `npm test`, `npm run build` reproduce the checked-in assets.
- Ship `../static/ui` with the Python package. Node is never required in the running container.
- Keep React in a separate hashed chunk: the entry URL has a version query, so importing that entry from a dynamic chunk creates a duplicate runtime.
- Keep existing auth and payment APIs. Only a paid response from the backend may show a receipt.
- New public UI text belongs in `../ui_texts.json`; it is included in the visual editor.
- CSS must remain scoped to `.rw-ui` and respect the configured palette, font, corner radius and reduced motion.
- After rebuilding, regenerate gzip siblings for static assets before packaging.
