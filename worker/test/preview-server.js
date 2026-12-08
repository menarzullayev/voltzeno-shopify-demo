// Local preview of the widget: real widget files + real Worker handler, with a scripted stand-in for Claude.
// No key, no cost. Run: node test/preview-server.js  then open http://localhost:8788
import http from "node:http";
import { readFile } from "node:fs/promises";
import { handle } from "../src/index.js";

const PORT = 8788;
const ORIGIN = `http://localhost:${PORT}`;
const theme = new URL("../../theme/horizon/assets/", import.meta.url);
const scripted = () => ({
  messages: {
    create: async ({ messages }) => {
      const last = messages.at(-1).content.toLowerCase();
      if (last.includes("fail")) throw new Error("scripted failure");
      const answer = /under|\$/.test(last)
        ? { type: "recommendation", message: "Volt Cube 65W charges a laptop and a phone together.", chips: ["Need a cable too"], products: ["volt-cube-65w", "made-up-handle"] }
        : { type: "question", message: "What is your budget?", chips: ["Under $30", "Under $60"], products: [] };
      return { stop_reason: "end_turn", content: [{ type: "text", text: JSON.stringify(answer) }], usage: {} };
    },
  },
});
const page = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Volt AI preview</title><link rel="stylesheet" href="/voltzeno.css"><link rel="stylesheet" href="/volt-ai.css">
<body style="font-family:system-ui;background:var(--vz-bg);color:var(--vz-text)"><h1>Widget preview (scripted answers)</h1>
<div data-volt-ai="${ORIGIN}"></div><script src="/volt-ai.js" defer></script>`;

http.createServer(async (req, res) => {
  if (req.url === "/chat" || req.url === "/event") {
    const body = Buffer.concat(await req.toArray()).toString();
    const out = await handle(new Request(ORIGIN + req.url, { method: req.method, headers: { origin: ORIGIN }, body: req.method === "POST" ? body : undefined }),
      { ALLOWED_ORIGIN: ORIGIN, MODEL: "claude-haiku-5-5", ANTHROPIC_API_KEY: "preview-only" }, scripted);
    res.writeHead(out.status, Object.fromEntries(out.headers));
    return res.end(await out.text());
  }
  const name = req.url.slice(1);
  if (["voltzeno.css", "volt-ai.css", "volt-ai.js"].includes(name)) {
    res.writeHead(200, { "content-type": name.endsWith(".js") ? "text/javascript" : "text/css" });
    return res.end(await readFile(new URL(name, theme)));
  }
  res.writeHead(200, { "content-type": "text/html" });
  res.end(page);
}).listen(PORT, "127.0.0.1", () => console.log(ORIGIN));
