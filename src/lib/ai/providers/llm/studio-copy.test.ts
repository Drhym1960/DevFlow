import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { studioCopyProvider } from "./studio-copy";

describe("studio copy engine", () => {
  it("writes original MysticTxt-style copy instead of echoing the brief", async () => {
    const brief = {
      business: "MysticTxt",
      product: "MysticTxt is an app",
      extra: "Live Chat and Voice Call with advisors",
      assetLabels: ["Logo", "Advisor screen", "Live Chat", "Voice Call"],
    };
    const analysis = await studioCopyProvider.analyze(brief);
    const script = await studioCopyProvider.writeScript({
      brief,
      analysis,
      goal: "app-promo",
      tone: "Professional",
      language: "en",
      presenterName: "Amara Okonkwo",
    });
    assert.match(script.voiceover, /MysticTxt/);
    assert.match(script.voiceover, /Live Chat/);
    assert.notEqual(script.voiceover.trim(), brief.product);
    assert.ok(script.beats.length >= 5);
    assert.equal(script.cta.length > 0, true);
  });

  it("keeps a client-locked Pair Group Worldwide script word for word", async () => {
    const locked = {
      headline: "PAIR GROUP WORLDWIDE",
      voiceover: "Welcome to Pair Group Worldwide, where strangers become friends and borders don't matter!",
      beats: [{ id: "title", line: "Welcome to Pair Group Worldwide", visual: "3D lettering" }],
      cta: "JOIN US TODAY!",
      captions: "Welcome to Pair Group Worldwide",
      language: "en",
      provider: "pair-group-worldwide",
    };
    const script = await studioCopyProvider.writeScript({
      brief: {
        business: "PAIR GROUP WORLDWIDE",
        product: "friendship pairing",
        lockedScript: locked,
      },
      analysis: {
        productSummary: "",
        audience: "",
        sellingPoints: [],
        benefits: [],
        tone: "Energetic",
        bestAssets: [],
        callToAction: "JOIN US TODAY!",
        provider: "studio-copy",
      },
      goal: "social",
      tone: "Energetic",
      language: "en",
      presenterName: "Yuna Han",
    });
    assert.equal(script.voiceover, locked.voiceover);
    assert.equal(script.cta, "JOIN US TODAY!");
  });
});
