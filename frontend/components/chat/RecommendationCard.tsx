"use client";

import { motion } from "framer-motion";
import { ArrowRight, Check, Star } from "lucide-react";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { Recommendation } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface Props {
  rec: Recommendation;
  onCompare?: (id: string) => void;
  onSelect?: (rec: Recommendation) => void;
}

export function RecommendationCard({ rec, onCompare, onSelect }: Props) {
  const effective = rec.effective_monthly_after_credits || rec.estimated_monthly;
  const sourceLink = rec.source_url || (rec.citations && rec.citations[0]);

  return (
    <motion.div
      whileHover={{ y: -2 }}
      className="recommendation-card group"
    >
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant={rec.rank === 1 ? "success" : "secondary"}>
              #{rec.rank} {rec.carrier}
            </Badge>
            <span className="text-xs text-muted-foreground">Confidence {Math.round(rec.confidence * 100)}%</span>
          </div>
          <h4 className="mt-1.5 text-xl font-semibold tracking-tight">{rec.title}</h4>
        </div>
        <div className="text-right">
          <div className="text-3xl font-semibold tabular-nums tracking-tighter">
            {formatCurrency(effective)}
            <span className="text-sm font-normal text-muted-foreground">/mo effective</span>
          </div>
          {rec.first_year_total && (
            <div className="text-xs text-muted-foreground">~{formatCurrency(rec.first_year_total)} first year (after credits)</div>
          )}
        </div>
      </div>

      <div className="mt-4 space-y-2">
        {rec.key_benefits.slice(0, 3).map((b, i) => (
          <div key={i} className="flex items-start gap-2 text-sm">
            <Check className="mt-0.5 h-4 w-4 text-emerald-500 shrink-0" />
            <span>{b}</span>
          </div>
        ))}
      </div>

      {rec.tradeoffs.length > 0 && (
        <div className="mt-3 text-xs text-muted-foreground border-l-2 pl-3 border-muted">
          Trade-off: {rec.tradeoffs[0]}
        </div>
      )}

      {/* Always-on disclaimer + hyperlink per user requirement */}
      <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-3 text-[11px] text-amber-800 dark:bg-amber-950 dark:text-amber-200">
        Verify final pricing, taxes, eligibility, and credit details on the carrier site before purchasing. Offers change frequently.
        {sourceLink && (
          <>
            {" "}
            <a href={sourceLink} target="_blank" rel="noopener noreferrer" className="underline font-medium">
              View source
            </a>
            {rec.as_of && ` (as of ${rec.as_of})`}.
          </>
        )}
      </div>

      <div className="mt-5 flex flex-wrap gap-2">
        <Button size="sm" onClick={() => onSelect?.(rec)}>
          Choose this option <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
        </Button>
        {onCompare && (
          <Button size="sm" variant="outline" onClick={() => onCompare(rec.plan_id || rec.id)}>
            Compare
          </Button>
        )}
      </div>

      {rec.citations && rec.citations.length > 0 && (
        <div className="mt-3 text-[10px] text-muted-foreground">
          Sources: {rec.citations.slice(0, 2).join(", ")} {rec.live_research_used ? "(live research used)" : ""}
        </div>
      )}
    </motion.div>
  );
}
