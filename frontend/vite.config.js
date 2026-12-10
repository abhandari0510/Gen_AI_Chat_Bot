import react from '@vitejs/plugin-react';
import { defineConfig, loadEnv } from 'vite';
import faroUploader from '@grafana/faro-rollup-plugin';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');

  return {
    plugins: [
      react(),

      faroUploader({
        appName: 'Ollama_AI_Assistant',
        endpoint: 'https://faro-endpoint-url/faro/api/v1',
        appId: 'id-here',
        stackId: 'stack-id-here',
        apiKey: 'api-key-here',
        gzipContents: true,
      }),
    ],

    build: {
      sourcemap: 'hidden',
    },
  };
});
