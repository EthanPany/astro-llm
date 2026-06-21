import type { FC } from "react";
import { Dashboard } from "../components/Dashboard"; // the "aurora" (modern) layout
import { AlmanacLayout } from "./AlmanacLayout";
import { CourtLayout } from "./CourtLayout";
import { InkLayout } from "./InkLayout";
import { OracleLayout } from "./OracleLayout";
import type { LayoutProps } from "./shared";

// theme.layout key -> a COMPLETELY distinct layout component
export const LAYOUTS: Record<string, FC<LayoutProps>> = {
  almanac: AlmanacLayout,
  oracle: OracleLayout,
  court: CourtLayout,
  ink: InkLayout,
  aurora: Dashboard,
};
