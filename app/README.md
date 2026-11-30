# ReelMitra app (Expo)

```bash
npm install
npx expo start        # demo mode: sample data, no backend needed
npx tsc --noEmit && npx expo lint
```

Set `expo.extra.apiUrl` (backend URL), `supabaseUrl` and `supabaseAnonKey` in `app.json`
to leave demo mode (sign-in is skipped until Supabase is set), and run
`npx eas-cli@latest init` to get the `projectId` push notifications need. Builds and store
submission: `npx eas-cli@latest build --platform all` / `submit`.

Screens: `src/app/onboarding/*` (welcome → niche → style → Instagram → plan),
`src/app/(tabs)/*` (Home with approvals, Create, Settings), `src/app/reel/[id].tsx` (preview).
