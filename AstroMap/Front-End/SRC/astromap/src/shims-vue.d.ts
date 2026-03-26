/* eslint-disable */
declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

declare module '*.webp' {
  const value: any;
  export = value;
}

// declare module 'bootstrap/js/dist/toast';