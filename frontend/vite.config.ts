import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [
		sveltekit({
			// required for flask/hosting
			router: { type: 'hash' },
			adapter: adapter({
				pages: "../website/dist",
				assets: "../website/dist",
				fallback: '404.html',
				precompress: false,
				strict: true
			}),
			alias: {
				$lib: './src/lib',
				'$lib/*': './src/lib/*',
				'@/*': './*'
			}
		}),
		tailwindcss()
	],
	optimizeDeps: {
		exclude: ['layerchart', '@layerstack/svelte-stores', '@layerstack/utils']
	},
	ssr: {
		noExternal: ['layerchart', '@layerstack/svelte-stores', '@layerstack/utils']
	},
	server: {
		host: true,
		strictPort: true,
		hmr: {
			// development port
			clientPort: 5173
		},
		allowedHosts: ["owobot.com", "example.com"]
	}
});