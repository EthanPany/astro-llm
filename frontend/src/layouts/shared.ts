import type { AlmanacCard } from "../types";

export function splitSummary(s: string): { zh: string; en: string } {
  const i = s.indexOf("。");
  if (i >= 0) return { zh: s.slice(0, i + 1).trim(), en: s.slice(i + 1).trim() };
  return { zh: s, en: "" };
}

export const DO_DONT: Record<string, { yi: string[]; ji: string[] }> = {
  speed_up: { yi: ["大型重构", "啃硬骨头", "长链路任务", "架构评审"], ji: ["畏首畏尾", "拖延决策"] },
  hold: { yi: ["常规迭代", "补写测试", "写文档", "小步快跑"], ji: ["豪赌一把", "深夜上线"] },
  conserve: { yi: ["反复核对", "留存额度", "人工复查", "明日再战"], ji: ["一把梭哈上 prod", "盲信首答", "force-push"] },
};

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
export function fortuneWord(iq: number): string {
  if (iq >= 132) return "大吉";
  if (iq >= 116) return "中吉";
  if (iq >= 96) return "小吉";
  return "平";
}
export function inkWord(iq: number): string {
  if (iq >= 128) return "清明";
  if (iq >= 108) return "中和";
  if (iq >= 90) return "微浊";
  return "滞";
}

// per-status single-glyph verdict in different idioms
export function statusVerdict(status: string, idiom: "almanac" | "ink" | "court"): string {
  const spike = status.includes("夯爆");
  const slug = status.includes("低迷");
  if (idiom === "almanac") return spike ? "宜" : slug ? "忌" : "平";
  if (idiom === "ink") return spike ? "可" : slug ? "否" : "半";
  return spike ? "FOR" : slug ? "AGNST" : "HUNG";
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
