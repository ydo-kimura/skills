import { fileURLToPath } from "node:url";
import { createMDX } from "fumadocs-mdx/next";

export default createMDX()({
  output: "standalone",
  outputFileTracingRoot: fileURLToPath(new URL("../../", import.meta.url)),
  reactStrictMode: true,
});
