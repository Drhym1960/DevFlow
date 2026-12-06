import { mkdir } from "fs/promises";
import path from "path";
import { spawn } from "child_process";
import type { TtsProvider } from "@/lib/ai/ports";
import { studioLipSync } from "../lipsync/studio";
import { resolveStudioVoice } from "./voices";

const EDGE_VOICES: Record<string, string> = {
  "bold-male": "en-US-GuyNeural",
  "deep-male": "en-US-DavisNeural",
  "energy-male": "en-US-AndrewNeural",
  "formal-male": "en-US-GuyNeural",
  "warm-female": "en-US-JennyNeural",
  "silk-female": "en-US-AriaNeural",
  "bright-female": "en-US-AriaNeural",
  "luxe-female": "en-US-AriaNeural",
};

function run(cmd: string, args: string[]) {
  return new Promise<void>((resolve, reject) => {
    const child = spawn(cmd, args, { stdio: ["ignore", "pipe", "pipe"] });
    let err = "";
    child.stderr.on("data", (d) => {
      err += d.toString();
    });
    child.on("exit", (code) => {
      if (code === 0) resolve();
      else reject(new Error(err.slice(-600) || `${cmd} exited ${code}`));
    });
  });
}

function edgeBin() {
  return process.env.EDGE_TTS_BIN || path.join(process.env.HOME ?? "", ".local/bin/edge-tts");
}

export const localTtsProvider: TtsProvider = {
  status: () => ({
    id: "local-neural-tts",
    kind: "tts",
    label: "Studio neural voice (edge-tts)",
    configured: true,
    notes: "Natural American English fallback when OpenAI and ElevenLabs keys are not set.",
  }),

  async synthesize({ text, voiceId, language, gender }) {
    const visemes = studioLipSync.align(text, language);
    const studio = resolveStudioVoice(voiceId, gender);
    const voice = EDGE_VOICES[studio.id] ?? (studio.gender === "male" ? "en-US-GuyNeural" : "en-US-AriaNeural");
    const rel = path.join("audio", `${Date.now()}-${studio.id}.mp3`);
    const full = path.join(process.env.STORAGE_DIR ?? "./data", rel);
    await mkdir(path.dirname(full), { recursive: true });
    try {
      await run(edgeBin(), ["--voice", voice, "--rate=+7%", "--text", text, "--write-media", full]);
      return { audioPath: rel, visemes, provider: "edge-tts" };
    } catch {
      return { audioPath: null, visemes, provider: "unconfigured" };
    }
  },
};
