import { motion } from "framer-motion";
import { Sparkles, Wand2 } from "lucide-react";
import type { DashboardPayload } from "../types";
import { useI18n } from "../i18n/I18nProvider";
import { doDont, localizedSummary } from "../layouts/shared";
import { AnimatedNumber } from "./ui/AnimatedNumber";
import { ProviderIcon } from "./ui/ProviderIcon";
import "./HeroPanel.css";

export function HeroPanel({ dash, onOpenMatch }: { dash: DashboardPayload; onOpenMatch: () => void }) {
  const { t, lang } = useI18n();
  const h = dash.headline;
  const action = h.suggestion.action;
  const dd = doDont(action, lang);
  const top = dash.cards.find((c) => c.model_id === h.top_model_id) ?? dash.cards[0];
  const summary = localizedSummary(h.summary, lang);

  return (
    <section className="hero panel">
      <div className="hero-main">
        <div className="hero-kicker">
          <Sparkles size={13} /> {t("hero.kicker")} · {chineseYear(dash.date)}
        </div>
        <h1 className="hero-headline">{summary}</h1>

        <div className="hero-almanac">
          <div className="ya">
            <span className="ya-lab yi">{t("hero.do")}</span>
            <div className="ya-items">{dd.yi.map((x) => <span key={x}>{x}</span>)}</div>
          </div>
          <div className="ya">
            <span className="ya-lab ji">{t("hero.avoid")}</span>
            <div className="ya-items">{dd.ji.map((x) => <span key={x}>{x}</span>)}</div>
          </div>
        </div>

        <motion.button
          className="hero-cta"
          onClick={onOpenMatch}
          whileHover={{ scale: 1.025 }}
          whileTap={{ scale: 0.98 }}
        >
          <Wand2 size={17} />
          <span>
            {t("cta.findMatch")}
            <em>{t("cta.findMatchSub")}</em>
          </span>
        </motion.button>
      </div>

      <div className="hero-side">
        <div className="hero-iq">
          <span className="hero-iq-lab">{t("hero.overallIq")}</span>
          <AnimatedNumber value={h.overall_iq} decimals={0} className="tnum hero-iq-val" />
          <div className="hero-iq-ring" style={{ "--p": `${Math.min(100, (h.overall_iq / 150) * 100)}%` } as React.CSSProperties} />
        </div>
        {top && (
          <div className="hero-top">
            <span className="hero-top-lab">{t("hero.topStar")}</span>
            <div className="hero-top-row">
              <span className="hero-top-ico" style={{ background: `color-mix(in srgb, ${top.color} 18%, transparent)` }}>
                <ProviderIcon family={top.family} size={18} color={top.color} />
              </span>
              <span className="hero-top-name">{top.display_name}</span>
            </div>
            <span className={`hero-action ${action}`}>{t(`action.${action}` as never)}</span>
          </div>
        )}
      </div>
    </section>
  );
}

function chineseYear(date: string): string {
  const y = parseInt(date.slice(0, 4), 10);
  const stems = ["庚", "辛", "壬", "癸", "甲", "乙", "丙", "丁", "戊", "己"];
  const branches = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"];
  const animals = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"];
  const bi = (((y - 2020) % 12) + 12) % 12;
  return `${stems[((y % 10) + 10) % 10]}${branches[bi]}年 属${animals[bi]}`;
}
