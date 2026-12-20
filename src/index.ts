import type { ExtensionAPI } from "@oh-my-pi/pi-coding-agent";

const executable = "omp-template-text-stats";

async function textStats(text: string, signal?: AbortSignal): Promise<string> {
  const timeout = AbortSignal.timeout(5_000);
  const stop = signal ? AbortSignal.any([signal, timeout]) : timeout;
  stop.throwIfAborted();

  let child;
  try {
    child = Bun.spawn([executable], {
      stdin: new Blob([text]),
      stdout: "pipe",
      stderr: "pipe",
      signal: stop,
    });
  } catch (error) {
    if (error instanceof Error && "code" in error && error.code === "ENOENT") {
      throw new Error(`Missing ${executable} on PATH. From the plugin checkout, run: cargo install --path . --locked`);
    }
    throw error;
  }

  const [stdout, stderr, status] = await Promise.all([
    child.stdout.text(),
    child.stderr.text(),
    child.exited,
  ]);
  stop.throwIfAborted();
  if (status !== 0) {
    throw new Error(stderr.trim() || `${executable} exited with status ${status}`);
  }
  return stdout.trimEnd();
}

export default function textStatsExtension(pi: ExtensionAPI) {
  pi.registerTool({
    name: "template_text_stats",
    label: "Template Text Stats",
    description: "Count Unicode-whitespace-separated words and lines in literal text, not a file path.",
    parameters: pi.zod.object({ text: pi.zod.string().describe("Literal text to count") }),
    approval: "read",
    async execute(_id, { text }, signal) {
      return { content: [{ type: "text", text: await textStats(text, signal) }], details: {} };
    },
  });

  pi.registerCommand("template-text-stats", {
    description: "Count words and lines without calling a model",
    async handler(args) {
      pi.sendMessage(
        { customType: "template-text-stats", content: await textStats(args), display: true },
        { triggerTurn: false },
      );
    },
  });
}
