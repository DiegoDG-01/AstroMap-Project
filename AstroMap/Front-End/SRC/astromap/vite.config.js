import {defineConfig} from 'vite';
import vue from '@vitejs/plugin-vue';
import {fileURLToPath} from 'url';
import path from 'path';
import cesium from 'vite-plugin-cesium';


const __filename = fileURLToPath(import.meta.url);
const pathSegments = path.dirname(__filename);

export default defineConfig({
    plugins: [vue(), cesium()],
    assetsInclude: ['**/*.glb'],
    resolve: {
        alias: {
            '@': path.resolve(pathSegments, './src')
        },
        extensions: ['.js', '.ts', '.jsx', '.tsx', '.json', '.vue']
    }
});