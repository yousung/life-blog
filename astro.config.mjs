import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://health.lovizu.com',
  output: 'static',
  markdown: {
    syntaxHighlight: 'prism',
    shikiConfig: { theme: 'github-light' }
  }
});
