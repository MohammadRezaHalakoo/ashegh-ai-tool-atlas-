import {defineConfig} from 'astro/config';
import react from '@astrojs/react';
import tailwindcss from '@tailwindcss/vite';
export default defineConfig({
  site:'https://mohammadrezahalakoo.github.io',
  base:'/ashegh-ai-tool-atlas-/',
  output:'static',
  build:{format:'directory'},
  publicDir:"./src/no-public-assets",
  integrations:[react()],
  vite:{plugins:[tailwindcss()]},
});
