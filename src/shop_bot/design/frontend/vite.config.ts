import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import {fileURLToPath, URL} from 'node:url';
export default defineConfig({plugins: [react()], resolve: {alias: {'@': fileURLToPath(new URL('./src', import.meta.url))}}, build: {outDir: '../static/ui', emptyOutDir: true, rollupOptions: {input: 'src/main.tsx', output: {entryFileNames: 'shop-ui.js', assetFileNames: 'shop-ui.[ext]', manualChunks(id) {if(/node_modules\/(react|react-dom|scheduler)\//.test(id.replaceAll('\\','/')))return 'react-runtime';}}}}});
