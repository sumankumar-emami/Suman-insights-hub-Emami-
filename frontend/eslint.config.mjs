import { fileURLToPath } from "node:url";

import nextVitals from "eslint-config-next/core-web-vitals";

const frontendRoot = fileURLToPath(new URL(".", import.meta.url));
const config = [
  ...nextVitals,
  {
    ignores: [
      "node_modules/**",
      ".next/**",
      "coverage/**",
      "lib/api-schema.ts",
    ],
  },
  {
    settings: {
      next: {
        rootDir: frontendRoot,
      },
    },
  },
];

export default config;
