import type { BrandBrief, ScriptDraft } from "@/lib/ai/ports";

export const PAIR_GROUP_NAME = "PAIR GROUP WORLDWIDE";

export const PAIR_GROUP_COLORS = ["#0B1C3A", "#D4AF37", "#F4F1EA"];

export const PAIR_GROUP_TAGLINE = "ONE WORLD. DIFFERENT PEOPLE. MEANINGFUL CONNECTIONS.";

export const PAIR_GROUP_CTA = "JOIN US TODAY!";

const STILL = (file: string) => `public/campaigns/pair-group-worldwide/${file}`;

export const PAIR_GROUP_STILLS = [
  STILL("card-globe.png"),
  STILL("card-smiles.png"),
  STILL("card-title.png"),
  STILL("card-step-upload.png"),
  STILL("card-step-paired.png"),
  STILL("card-step-chat.png"),
  STILL("card-group.png"),
  STILL("card-finale.png"),
];

export const PAIR_GROUP_VOICEOVER = [
  "What if you could make a new friend anywhere in the world? Someone from a different country, culture and background?",
  "Welcome to Pair Group Worldwide, where strangers become friends and borders don't matter!",
  "Simply upload your picture, let our admin pair you with another member, and start building a genuine international friendship!",
  "Whether you're in America, Canada, Brazil, Korea, Nigeria, the UK or anywhere in the world, your next friendship could be just one pairing away! Join Pair Group Worldwide today!",
].join(" ");

export type CampaignBeat = ScriptDraft["beats"][number] & {
  duration: number;
  stillPath: string;
  titleOverlay?: string;
};

export const PAIR_GROUP_BEATS: CampaignBeat[] = [
  {
    id: "open-globe",
    line: "What if you could make a new friend anywhere in the world?",
    visual: "Diverse friends from America, Nigeria, Korea, Canada, Brazil, Britain and Europe around a rotating globe",
    duration: 3.5,
    stillPath: STILL("card-globe.png"),
  },
  {
    id: "open-smiles",
    line: "Someone from a different country, culture and background?",
    visual: "Close cinematic smiles across cultures",
    duration: 3.5,
    stillPath: STILL("card-smiles.png"),
  },
  {
    id: "title",
    line: "Welcome to Pair Group Worldwide, where strangers become friends and borders don't matter!",
    visual: "PAIR GROUP WORLDWIDE in large gold 3D lettering over a luminous globe",
    duration: 8,
    stillPath: STILL("card-title.png"),
    titleOverlay: "PAIR GROUP WORLDWIDE",
  },
  {
    id: "step-upload",
    line: "Simply upload your picture.",
    visual: "1. UPLOAD YOUR PICTURE",
    duration: 4.3,
    stillPath: STILL("card-step-upload.png"),
    titleOverlay: "1. UPLOAD YOUR PICTURE",
  },
  {
    id: "step-pair",
    line: "Let our admin pair you with another member.",
    visual: "2. GET PAIRED BY THE ADMIN",
    duration: 4.4,
    stillPath: STILL("card-step-paired.png"),
    titleOverlay: "2. GET PAIRED BY THE ADMIN",
  },
  {
    id: "step-chat",
    line: "And start building a genuine international friendship!",
    visual: "3. CHAT AND MAKE FRIENDS",
    duration: 4.3,
    stillPath: STILL("card-step-chat.png"),
    titleOverlay: "3. CHAT AND MAKE FRIENDS",
  },
  {
    id: "world",
    line: "Whether you're in America, Canada, Brazil, Korea, Nigeria, the UK or anywhere in the world, your next friendship could be just one pairing away!",
    visual: "Joyful multicultural group around a glowing globe",
    duration: 9.2,
    stillPath: STILL("card-group.png"),
  },
  {
    id: "cta",
    line: "Join Pair Group Worldwide today!",
    visual: `${PAIR_GROUP_NAME}. ${PAIR_GROUP_TAGLINE} ${PAIR_GROUP_CTA}`,
    duration: 2.8,
    stillPath: STILL("card-finale.png"),
    titleOverlay: PAIR_GROUP_CTA,
  },
];

export const PAIR_GROUP_SCRIPT: ScriptDraft = {
  headline: PAIR_GROUP_NAME,
  voiceover: PAIR_GROUP_VOICEOVER,
  beats: PAIR_GROUP_BEATS.map(({ id, line, visual }) => ({ id, line, visual })),
  cta: PAIR_GROUP_CTA,
  captions: PAIR_GROUP_VOICEOVER,
  language: "en",
  provider: "pair-group-worldwide",
};

export function isPairGroupIdea(text: string) {
  return /pair\s*group\s*worldwide/i.test(text);
}

export function pairGroupBrief(idea: string): BrandBrief {
  return {
    business: PAIR_GROUP_NAME,
    product: "International friendship pairing programme and Facebook community",
    extra: idea,
    idea,
    colors: PAIR_GROUP_COLORS,
    durationSeconds: 40,
    voiceId: "bright-female",
    assetLabels: [
      "Rotating globe with diverse friends",
      "PAIR GROUP WORLDWIDE title",
      "Upload your picture",
      "Get paired by the admin",
      "Chat and make friends",
      "Finale lockup",
    ],
    assetPaths: PAIR_GROUP_STILLS,
    lockedScript: PAIR_GROUP_SCRIPT,
    campaign: "pair-group-worldwide",
  };
}
