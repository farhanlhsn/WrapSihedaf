import { Gauge } from "lucide-react";

import { FAST_REGULAR_NOTE } from "@/components/dashboard/ResultKind";

/**
 * Shown next to an AF/AFL result when the AI service flagged a fast, regular
 * rhythm (`takikardia_teratur`): the model is known to read sinus tachycardia
 * as AF/AFL, so the reader gets the caveat with the alarm, not after it.
 */
export function FastRegularNote({ className = "" }: Readonly<{ className?: string }>) {
  return (
    <p
      className={`flex gap-3 rounded-[16px] border border-warn-500/40 bg-warn-50 px-4 py-3 text-[0.9375rem] leading-[1.55] text-primary-900 ${className}`}
      role="note"
    >
      <Gauge
        aria-hidden="true"
        className="mt-0.5 size-5 shrink-0 text-warn-700"
        strokeWidth={2.25}
      />
      <span>{FAST_REGULAR_NOTE}</span>
    </p>
  );
}
