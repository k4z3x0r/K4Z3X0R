#!/usr/bin/env node
/**
 * Zero-dependency cross-platform Chromium CDP frame-by-frame motion capturer.
 * Works identically on Windows (Chrome/Edge) and GitHub Actions ubuntu-latest (google-chrome).
 * Usage: node capture_cinema.mjs --html <path> --out <dir> --width 960 --height 456 --frames 56 --theme dark --metrics <jsonPath>
 */

import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import net from "node:net";
import { spawn } from "node:child_process";
import { pathToFileURL } from "node:url";

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i += 2) {
    const k = argv[i].replace(/^--/, "");
    out[k] = argv[i + 1];
  }
  return out;
}

function findBrowser() {
  const candidates = process.platform === "win32"
    ? [
        process.env.CHROME_PATH,
        "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
        "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
      ]
    : [
        process.env.CHROME_PATH,
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
      ];
  for (const c of candidates) {
    if (c && fs.existsSync(c)) return c;
  }
  throw new Error("No Chromium/Chrome/Edge binary found.");
}

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, "127.0.0.1", () => {
      const port = srv.address().port;
      srv.close(() => resolve(port));
    });
    srv.on("error", reject);
  });
}

async function waitForWsUrl(port, timeoutMs = 15000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const resp = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (resp.ok) {
        const targets = await resp.json();
        const page = targets.find((t) => t.type === "page" && t.webSocketDebuggerUrl);
        if (page) return page.webSocketDebuggerUrl;
      }
    } catch {}
    await new Promise((r) => setTimeout(r, 120));
  }
  throw new Error("Timed out waiting for Chromium CDP endpoint.");
}

class CDPClient {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.nextId = 1;
    this.pending = new Map();
  }
  connect() {
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.wsUrl);
      this.ws.addEventListener("open", () => resolve());
      this.ws.addEventListener("error", (err) => reject(err));
      this.ws.addEventListener("message", (ev) => {
        const msg = JSON.parse(String(ev.data));
        if (msg.id && this.pending.has(msg.id)) {
          const { res, rej } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) rej(new Error(msg.error.message || JSON.stringify(msg.error)));
          else res(msg.result);
        }
      });
    });
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

async function main() {
  const args = parseArgs(process.argv);
  const htmlPath = path.resolve(args.html);
  const outDir = path.resolve(args.out);
  const width = Number(args.width || 960);
  const height = Number(args.height || 456);
  const frames = Number(args.frames || 56);
  const theme = args.theme || "dark";
  const metrics = args.metrics ? JSON.parse(fs.readFileSync(args.metrics, "utf8")) : {};

  fs.mkdirSync(outDir, { recursive: true });
  const browser = findBrowser();
  const port = await getFreePort();
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), "k4-cdp-"));

  const child = spawn(
    browser,
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--disable-dev-shm-usage",
      "--disable-gpu-sandbox",
      "--hide-scrollbars",
      "--mute-audio",
      "--allow-file-access-from-files",
      `--remote-debugging-port=${port}`,
      `--user-data-dir=${userDataDir}`,
      `--window-size=${width},${height}`,
      "about:blank",
    ],
    { stdio: "ignore" }
  );

  let client;
  try {
    const wsUrl = await waitForWsUrl(port);
    client = new CDPClient(wsUrl);
    await client.connect();

    await client.send("Page.enable");
    await client.send("Runtime.enable");
    await client.send("Emulation.setDeviceMetricsOverride", {
      width,
      height,
      deviceScaleFactor: 1,
      mobile: false,
    });

    const url = pathToFileURL(htmlPath).href;
    await client.send("Page.navigate", { url });

    // Wait for page + bundled fonts to be 100% ready
    await client.send("Runtime.evaluate", {
      expression: `(async () => {
        while (document.readyState !== 'complete') await new Promise(r => setTimeout(r, 30));
        await document.fonts.ready;
        window.initScene(${JSON.stringify(theme)}, ${JSON.stringify(metrics)});
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        return true;
      })()`,
      awaitPromise: true,
    });

    for (let i = 0; i < frames; i++) {
      const u = i / frames;
      await client.send("Runtime.evaluate", {
        expression: `(() => {
          window.renderFrame(${u});
          return new Promise(r => requestAnimationFrame(() => r(true)));
        })()`,
        awaitPromise: true,
      });
      const { data } = await client.send("Page.captureScreenshot", {
        format: "png",
        clip: { x: 0, y: 0, width, height, scale: 1 },
      });
      const fname = path.join(outDir, `frame_${String(i).padStart(3, "0")}.png`);
      fs.writeFileSync(fname, Buffer.from(data, "base64"));
    }
    console.log(`CAPTURED ${frames} frames (${width}x${height} ${theme}) -> ${outDir}`);
  } finally {
    if (client) client.close();
    try { child.kill("SIGKILL"); } catch {}
    setTimeout(() => {
      try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
    }, 250);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
