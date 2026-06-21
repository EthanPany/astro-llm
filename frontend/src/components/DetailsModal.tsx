import { Table2 } from "lucide-react";
import type { AlmanacCard } from "../types";
import { useI18n } from "../i18n/I18nProvider";
import { CompareTable } from "./CompareTable";
import { Modal } from "./ui/Modal";

export function DetailsModal({ open, onClose, cards }: { open: boolean; onClose: () => void; cards: AlmanacCard[] }) {
  const { t } = useI18n();
  return (
    <Modal open={open} onClose={onClose} size="xl" title={<span><Table2 size={18} /> {t("compare.title")}</span>}>
      <CompareTable cards={cards} />
    </Modal>
  );
}
