import { Sparkles } from "lucide-react";
import { useTranslation } from "react-i18next";

export function AIBadge() {
  const { t } = useTranslation();

  return (
    <div className="relative group">
      <div className="flex items-center justify-center p-2 bg-neutral-900/80 backdrop-blur border border-fuchsia-500/50 rounded-xl text-fuchsia-400 shadow-lg cursor-help transition-colors hover:bg-fuchsia-500/20">
        <Sparkles className="w-4 h-4" />
      </div>
      <div className="absolute top-full right-0 mt-2 w-56 p-3 bg-neutral-900 border border-neutral-800 rounded-xl shadow-xl text-xs text-neutral-300 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-[100] pointer-events-none">
        <p className="font-bold text-fuchsia-400 mb-1">{t("ui.common.aiGenerated")}</p>
        <p>{t("ui.common.aiTooltip")}</p>
      </div>
    </div>
  );
}
