import { PrismaClient } from "@prisma/client";
import bcrypt from "bcryptjs";
import { LIBRARY_PRESENTERS } from "../src/lib/presenters/catalog";

const db = new PrismaClient();

const templates = [
  {
    name: "App walkthrough",
    category: "Apps & Software",
    goal: "app-promo",
    description: "Presenter opens, product screens float, private CTA.",
    format: "vertical",
    scenePlan: JSON.stringify(["studio-presenter", "presenter-left-product-right", "floating-screens", "logo-cta"]),
  },
  {
    name: "Luxury product film",
    category: "Luxury",
    goal: "product-ad",
    description: "Stillness, material close-ups, quiet close.",
    format: "landscape",
    scenePlan: JSON.stringify(["lifestyle-presenter", "product-only", "presenter-right-product-left", "logo-cta"]),
  },
  {
    name: "Social offer",
    category: "Ecommerce",
    goal: "offer",
    description: "Fast hook, product proof, offer lockup.",
    format: "square",
    scenePlan: JSON.stringify(["presenter-full", "product-only", "presenter-pip", "logo-cta"]),
  },
  {
    name: "Fashion lookbook",
    category: "Fashion & Beauty",
    goal: "product-ad",
    description: "Standing presenter talks fashion while walking, turning and gesturing; lookbook stills sit beside her.",
    format: "vertical",
    scenePlan: JSON.stringify(["presenter-full", "presenter-left-product-right", "presenter-right-product-left", "logo-cta"]),
  },
  {
    name: "International friendship",
    category: "Lifestyle",
    goal: "social",
    description: "16:9 Facebook promo: globe, PAIR GROUP WORLDWIDE title, three pairing steps, multicultural close.",
    format: "landscape",
    scenePlan: JSON.stringify([
      "lifestyle-presenter",
      "logo-cta",
      "floating-screens",
      "presenter-left-product-right",
      "presenter-right-product-left",
      "logo-cta",
    ]),
  },
  {
    name: "MysticTxt sample",
    category: "Apps & Software",
    goal: "app-promo",
    description: "Private advisors, Live Chat, Voice Call, Talk to a Live Coach.",
    format: "vertical",
    scenePlan: JSON.stringify([
      "studio-presenter",
      "presenter-left-product-right",
      "floating-screens",
      "product-only",
      "presenter-pip",
      "logo-cta",
    ]),
  },
];

async function main() {
  for (const p of LIBRARY_PRESENTERS) {
    await db.presenter.upsert({
      where: { slug: p.slug },
      update: {
        bio: p.bio,
        personality: p.personality,
        professionalStyle: p.professionalStyle,
        clothingStyle: p.clothingStyle,
        studioStyle: p.studioStyle,
        portraitUrl: p.portraitUrl,
      },
      create: {
        name: p.name,
        slug: p.slug,
        gender: p.gender,
        ageRange: p.ageRange,
        region: p.region,
        skinTone: p.skinTone,
        hair: p.hair,
        bodyType: p.bodyType,
        clothingStyle: p.clothingStyle,
        professionalStyle: p.professionalStyle,
        personality: p.personality,
        voiceId: p.voiceId,
        accent: p.accent,
        languages: p.languages.join(","),
        speakingTone: p.speakingTone,
        categories: p.categories.join(","),
        studioStyle: p.studioStyle,
        bio: p.bio,
        portraitSeed: p.slug,
        portraitUrl: p.portraitUrl,
        isCustom: false,
      },
    });
  }

  for (const t of templates) {
    const existing = await db.template.findFirst({ where: { name: t.name } });
    if (!existing) await db.template.create({ data: t });
  }

  const passwordHash = await bcrypt.hash("studio1234", 10);
  const user = await db.user.upsert({
    where: { email: "studio@devflow.ai" },
    update: {},
    create: {
      email: "studio@devflow.ai",
      passwordHash,
      name: "DevFlow Studio",
      company: "DevFlow",
      plan: "studio",
    },
  });

  const amara = await db.presenter.findUnique({ where: { slug: "amara-okonkwo" } });
  const yuna = await db.presenter.findUnique({ where: { slug: "yuna-han" } });
  await db.brandKit.upsert({
    where: { id: "seed-pair-group-kit" },
    update: {},
    create: {
      id: "seed-pair-group-kit",
      userId: user.id,
      name: "PAIR GROUP WORLDWIDE",
      businessName: "PAIR GROUP WORLDWIDE",
      productInfo:
        "International friendship pairing programme. Upload your picture, get paired by the admin, chat and make friends across America, Canada, Brazil, Korea, Nigeria, the UK and the world.",
      website: null,
      colors: JSON.stringify(["#0B1C3A", "#D4AF37", "#F4F1EA"]),
      fonts: JSON.stringify(["Cinzel", "Inter"]),
      defaultCta: "JOIN US TODAY!",
      preferredVoice: "bright-female",
      preferredStyle: "Premium dark studio",
      preferredPresenterId: yuna?.id,
    },
  });
  await db.brandKit.upsert({
    where: { id: "seed-mystictxt-kit" },
    update: {},
    create: {
      id: "seed-mystictxt-kit",
      userId: user.id,
      name: "MysticTxt",
      businessName: "MysticTxt",
      productInfo:
        "Private one-to-one conversations with experienced advisors through Live Chat and Voice Call.",
      website: "https://mystictxt.example",
      colors: JSON.stringify(["#0c0c14", "#d4a853", "#f4f1ea"]),
      fonts: JSON.stringify(["Fraunces", "Outfit"]),
      defaultCta: "Talk to a Live Coach",
      preferredVoice: "amara-warm",
      preferredStyle: "Premium dark studio",
      preferredPresenterId: amara?.id,
    },
  });

  console.log("Seeded library presenters, templates, and studio@devflow.ai / studio1234");
}

main()
  .then(() => db.$disconnect())
  .catch(async (e) => {
    console.error(e);
    await db.$disconnect();
    process.exit(1);
  });
