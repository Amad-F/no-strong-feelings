"use client";
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FileSearch, Briefcase, Scale, Map, Check, Loader2 } from "lucide-react";
import type { StepState } from "@/lib/taxonomy";

const ICONS = [FileSearch, Briefcase, Scale, Map];
const DEFAULTS = ["Reading your experience", "Checking what employers want", "Comparing your skills with the market", "Putting together your personal plan"];
const TIPS = [
  "A project you can show often beats a certificate you can only list.",
  "Recruiters scan a CV in about 7 seconds, so lead with your strongest, most relevant work.",
  "Numbers make CV bullets stick: users served, time saved, accuracy gained.",
  "Small, consistent weekly progress beats occasional cramming.",
  "Contributing to open source is a great way to get real code review.",
];

export default function Loading({ steps, role }: { steps: StepState[]; role: string }) {
  const [tip, setTip] = useState(0);
  useEffect(() => { const t = setInterval(() => setTip((x) => (x + 1) % TIPS.length), 3500); return () => clearInterval(t); }, []);
  const done = steps.filter((s) => s.status === "done").length;

  return (
    <div className="max-w-xl mx-auto text-center pt-6">
      <div className="relative w-36 h-36 mx-auto mb-8">
        <motion.div className="absolute inset-0 rounded-full border-2 border-cyan-400/30 border-t-cyan-300" animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 2.2, ease: "linear" }} />
        <motion.div className="absolute inset-4 rounded-full border-2 border-purple-400/30 border-b-purple-300" animate={{ rotate: -360 }} transition={{ repeat: Infinity, duration: 3.2, ease: "linear" }} />
        <div className="absolute inset-0 grid place-items-center">
          <div className="text-3xl font-bold gradient-text">{Math.round((done / 4) * 100)}%</div>
        </div>
      </div>
      <h2 className="text-2xl md:text-3xl font-bold tracking-tight">Building your path to <span className="gradient-text">{role}</span></h2>
      <p className="text-slate-400 text-sm mt-2">This usually takes under a minute.</p>

      <div className="glass rounded-2xl p-5 mt-8 text-left space-y-1">
        {steps.map((s, i) => {
          const Icon = ICONS[i];
          return (
            <motion.div key={i} initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.08 }}
              className={`flex items-center gap-3 rounded-xl px-3 py-3 transition ${s.status === "running" ? "bg-cyan-400/10" : ""}`}>
              <div className={`w-9 h-9 rounded-xl grid place-items-center shrink-0 transition ${s.status === "done" ? "bg-emerald-400/15 text-emerald-300" : s.status === "running" ? "bg-cyan-400/15 text-cyan-300" : "bg-slate-800/70 text-slate-600"}`}>
                {s.status === "done" ? <Check size={17} /> : s.status === "running" ? <Loader2 size={17} className="animate-spin" /> : <Icon size={17} />}
              </div>
              <div className={`text-sm ${s.status === "idle" ? "text-slate-500" : "text-slate-200"}`}>{s.message || DEFAULTS[i]}</div>
            </motion.div>
          );
        })}
      </div>

      <div className="h-12 mt-6">
        <AnimatePresence mode="wait">
          <motion.p key={tip} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} className="text-sm text-slate-400 italic">
            {TIPS[tip]}
          </motion.p>
        </AnimatePresence>
      </div>
    </div>
  );
}
