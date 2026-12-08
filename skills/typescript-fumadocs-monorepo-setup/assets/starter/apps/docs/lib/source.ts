import { loader } from "fumadocs-core/source";
import { defineDocs } from "fumadocs-mdx/macro";

const pages = defineDocs({
  dir: "../../docs",
  docs: { postprocess: { includeProcessedMarkdown: false } },
});

export const source = loader({
  baseUrl: "/docs",
  source: pages.toFumadocsSource(),
});
