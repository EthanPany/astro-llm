import type { AlmanacCard } from "../types";

export const isZh = (lang: string) => lang.startsWith("zh");
export const pick = (lang: string, en: string, zh: string) => (isZh(lang) ? zh : en);

export function splitSummary(s: string): { zh: string; en: string } {
  const i = s.indexOf("。");
  if (i >= 0) return { zh: s.slice(0, i + 1).trim(), en: s.slice(i + 1).trim() };
  return { zh: s, en: "" };
}

// backend summaries are bilingual "zh。 en." — show the half matching the locale
export function localizedSummary(s: string, lang: string): string {
  const { zh, en } = splitSummary(s);
  return isZh(lang) ? zh : en || zh;
}

const DO_DONT_ZH: Record<string, { yi: string[]; ji: string[] }> = {
  speed_up: { yi: ["大型重构", "啃硬骨头", "长链路任务", "架构评审"], ji: ["畏首畏尾", "拖延决策"] },
  hold: { yi: ["常规迭代", "补写测试", "写文档", "小步快跑"], ji: ["豪赌一把", "深夜上线"] },
  conserve: { yi: ["反复核对", "留存额度", "人工复查", "明日再战"], ji: ["一把梭哈上 prod", "盲信首答", "force-push"] },
};
const DO_DONT_EN: Record<string, { yi: string[]; ji: string[] }> = {
  speed_up: { yi: ["Big refactors", "Hard problems", "Long-chain tasks", "Architecture review"], ji: ["Hesitation", "Procrastination"] },
  hold: { yi: ["Routine iteration", "Add tests", "Write docs", "Small steps"], ji: ["Big gambles", "Late-night deploys"] },
  conserve: { yi: ["Double-check", "Save quota", "Human review", "Try tomorrow"], ji: ["All-in on prod", "Trusting first answer", "force-push"] },
};
export function doDont(action: string, lang: string): { yi: string[]; ji: string[] } {
  const src = isZh(lang) ? DO_DONT_ZH : DO_DONT_EN;
  return src[action] ?? src.hold;
}

export function chineseYear(date: string): string {
  const y = parseInt(date.slice(0, 4), 10);
  const stems = ["庚", "辛", "壬", "癸", "甲", "乙", "丙", "丁", "戊", "己"];
  const branches = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"];
  const animals = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"];
  const bi = (((y - 2020) % 12) + 12) % 12;
  return `${stems[((y % 10) + 10) % 10]}${branches[bi]}年 · 属${animals[bi]}`;
}

export function iqGrade(iq: number): string {
  if (iq >= 145) return "A+";
  if (iq >= 135) return "A";
  if (iq >= 125) return "A−";
  if (iq >= 110) return "B+";
  if (iq >= 95) return "B";
  if (iq >= 80) return "B−";
  return "C";
}

// auspicious word by overall fortune
export function fortuneWord(iq: number, lang = "zh"): string {
  const z = isZh(lang);
  if (iq >= 132) return z ? "大吉" : "GREAT";
  if (iq >= 116) return z ? "中吉" : "GOOD";
  if (iq >= 96) return z ? "小吉" : "FAIR";
  return z ? "平" : "EVEN";
}
export function inkWord(iq: number, lang = "zh"): string {
  const z = isZh(lang);
  if (iq >= 128) return z ? "清明" : "Clear";
  if (iq >= 108) return z ? "中和" : "Calm";
  if (iq >= 90) return z ? "微浊" : "Murky";
  return z ? "滞" : "Still";
}

// per-status verdict in different idioms (localized)
export function statusVerdict(status: string, idiom: "almanac" | "ink" | "court", lang = "zh"): string {
  const spike = status.includes("夯爆");
  const slug = status.includes("低迷");
  const z = isZh(lang);
  if (idiom === "almanac") {
    if (z) return spike ? "宜" : slug ? "忌" : "平";
    return spike ? "Rise" : slug ? "Dip" : "Hold";
  }
  if (idiom === "ink") {
    if (z) return spike ? "可" : slug ? "否" : "半";
    return spike ? "Yes" : slug ? "No" : "So-so";
  }
  return spike ? "FOR" : slug ? "AGNST" : "HUNG"; // court idiom (intentionally English)
}
export function statusClass(status: string): "good" | "warn" | "bad" {
  if (status.includes("夯爆")) return "good";
  if (status.includes("低迷")) return "bad";
  return "warn";
}

export function hexToRgb(hex: string): string {
  const m = hex.replace("#", "");
  const n = parseInt(m.length === 3 ? m.split("").map((c) => c + c).join("") : m, 16);
  return `${(n >> 16) & 255},${(n >> 8) & 255},${n & 255}`;
}

export function fmtMs(ms: number): string {
  return ms >= 1000 ? `${(ms / 1000).toFixed(1)}s` : `${ms}ms`;
}

export interface LayoutProps {
  dash: import("../types").DashboardPayload;
  onRefresh: () => void;
  refreshing: boolean;
  onOpenMatch: () => void;
}

export function topCard(cards: AlmanacCard[], id: string): AlmanacCard {
  return cards.find((c) => c.model_id === id) ?? cards[0];
}
