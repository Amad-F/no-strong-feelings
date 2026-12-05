"use client";
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  BookOpen, Award, Hammer, GitPullRequest, Users, ChevronDown, Unlock, Copy, Check, Download, ExternalLink, Clock, Wallet,
  RotateCcw, ArrowRight, CircleCheck, Circle, Lightbulb, CalendarPlus,
} from "lucide-react";
import type { Roadmap, Phase } from "@/lib/taxonomy";
import { API } from "@/lib/api";

const TYPE_STYLE: Record<string, { icon: typeof BookOpen; cls: string; label: string }> = {
  Course: { icon: BookOpen, cls: "text-sky-300 bg-sky-400/10 border-sky-400/40", label: "Course" },
  Certification: { icon: Award, cls: "text-amber-300 bg-amber-400/10 border-amber-400/40", label: "Certificate" },
  "Hands-On Project": { icon: Hammer, cls: "text-emerald-300 bg-emerald-400/10 border-emerald-400/40", label: "Build" },
  "Open Source": { icon: GitPullRequest, cls: "text-purple-300 bg-purple-400/10 border-purple-400/40", label: "Open source" },
  "Community / Event": { icon: Users, cls: "text-pink-300 bg-pink-400/10 border-pink-400/40", label: "Community" },
};

function CopyChip({ text }: { text: string }) {
  const [ok, setOk] = useState(false);
  return (
    <button onClick={() => { navigator.clipboard.writeText(text); setOk(true); setTimeout(() => setOk(false), 1200); }}
      className="inline-flex items-center gap-1.5 text-xs px-2.5 py-1.5 rounded-lg bg-emerald-400/10 border border-emerald-400/30 text-emerald-100 hover:bg-emerald-400/20 transition">
      {ok ? <Check size={12} /> : <Copy size={12} />} {ok ? "Copied!" : text}
    </button>
  );
}

function Ring({ value, total }: { value: number; total: number }) {
  const pct = total ? value / total : 0;
  const r = 30, c = 2 * Math.PI * r;
  return (
    <svg width="76" height="76" viewBox="0 0 76 76" className="-rotate-90">
      <circle cx="38" cy="38" r={r} stroke="rgba(148,163,184,0.15)" strokeWidth="7" fill="none" />
      <motion.circle cx="38" cy="38" r={r} stroke="url(#g)" strokeWidth="7" fill="none" strokeLinecap="round" strokeDasharray={c}
        initial={{ strokeDashoffset: c }} animate={{ strokeDashoffset: c * (1 - pct) }} transition={{ duration: 1.2, ease: "easeOut" }} />
      <defs><linearGradient id="g"><stop offset="0" stopColor="#67e8f9" /><stop offset="1" stopColor="#c084fc" /></linearGradient></defs>
    </svg>
  );
}

function PhaseCard({ p, i, done, toggle }: { p: Phase; i: number; done: Set<string>; toggle: (id: string) => void }) {
  const [open, setOpen] = useState(i === 0);
  const g = p.cv_injection_guide;
  const ids = p.milestones.map((_, j) => `${p.phase_number}-${j}`);
  const count = ids.filter((id) => done.has(id)).length;
  const complete = count === ids.length && ids.length > 0;

  return (
    <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.45, delay: 0.15 + i * 0.08 }}
      className="relative pl-14 phase-card">
      <div className={`absolute left-0 top-2 w-10 h-10 rounded-2xl grid place-items-center font-bold transition ${complete ? "bg-emerald-400 text-slate-950" : "bg-gradient-to-br from-cyan-400 to-purple-500 text-slate-950"}`}>
        {complete ? <Check size={18} /> : p.phase_number}
      </div>
      <div className="glass rounded-3xl p-5 md:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
          <div>
            <div className="text-xs font-medium text-cyan-300">{p.timeframe}</div>
            <h3 className="text-xl font-semibold tracking-tight">{p.theme}</h3>
          </div>
          <div className="flex items-center gap-2 text-xs text-slate-400 no-print">
            <div className="w-24 h-1.5 rounded-full bg-slate-800 overflow-hidden">
              <motion.div className="h-full bg-emerald-400" animate={{ width: `${(count / ids.length) * 100}%` }} />
            </div>
            {count}/{ids.length} done
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-3">
          {p.milestones.map((m, j) => {
            const s = TYPE_STYLE[m.type] || TYPE_STYLE.Course;
            const Icon = s.icon;
            const id = ids[j];
            const isDone = done.has(id);
            return (
              <motion.div key={j} whileHover={{ y: -2 }} className={`rounded-2xl border p-4 transition ${isDone ? "border-emerald-400/30 bg-emerald-400/5" : "border-slate-800 bg-slate-950/40 hover:border-slate-700"}`}>
                <div className="flex items-center justify-between mb-2.5">
                  <span className={`inline-flex items-center gap-1.5 text-[11px] px-2 py-0.5 rounded-full border ${s.cls}`}><Icon size={11} />{s.label}</span>
                  <div className="flex items-center gap-2">
                    {m.cost && <span className="text-[11px] text-slate-400">{m.cost === "$0" ? "Free" : m.cost}</span>}
                    <button onClick={() => toggle(id)} title={isDone ? "Mark as not done" : "Mark as done"} className="no-print text-slate-500 hover:text-emerald-300 transition">
                      {isDone ? <CircleCheck size={18} className="text-emerald-400" /> : <Circle size={18} />}
                    </button>
                  </div>
                </div>
                <div className={`font-medium text-sm leading-snug ${isDone ? "line-through text-slate-500" : ""}`}>
                  {m.url ? <a href={m.url} target="_blank" rel="noreferrer" className="hover:text-cyan-300 inline-flex gap-1">{m.title}<ExternalLink size={12} className="mt-0.5 shrink-0 no-print" /></a> : m.title}
                </div>
                {m.provider && <div className="text-xs text-slate-500 mt-1">{m.provider}</div>}
                {m.deliverable && <div className="text-xs text-slate-400 mt-2">🎯 {m.deliverable}</div>}
                {m.skills_gained.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-3">{m.skills_gained.map((k) => <span key={k} className="text-[10px] px-1.5 py-0.5 rounded-md bg-slate-800/80 text-slate-300">{k}</span>)}</div>
                )}
              </motion.div>
            );
          })}
        </div>

        <div className="mt-4 rounded-2xl border border-emerald-400/30 bg-gradient-to-r from-emerald-400/10 to-transparent">
          <button onClick={() => setOpen(!open)} className="w-full flex items-center justify-between px-4 py-3.5 text-sm">
            <span className="flex items-center gap-2 text-emerald-300 font-medium"><Unlock size={15} /> Update your CV · {g.unlock_at}</span>
            <ChevronDown size={16} className={`transition no-print text-emerald-300 ${open ? "rotate-180" : ""}`} />
          </button>
          <AnimatePresence initial={false}>
            {open && (
              <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
                <div className="px-4 pb-4 grid md:grid-cols-[180px_1fr] gap-4 text-sm">
                  <div>
                    <div className="text-slate-500 text-xs mb-1">Where on your CV</div>
                    <div className="font-medium">{g.target_section}</div>
                  </div>
                  <div className="space-y-3">
                    <div>
                      <div className="text-slate-500 text-xs mb-1.5">Skills to add (tap to copy)</div>
                      <div className="flex flex-wrap gap-1.5">{g.keywords_to_add.map((k) => <CopyChip key={k} text={k} />)}</div>
                    </div>
                    <div className="flex gap-2 text-slate-300 bg-slate-950/40 rounded-xl p-3"><Lightbulb size={16} className="text-amber-300 shrink-0 mt-0.5" />{g.actionable_advice}</div>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
          <div className="hidden print-open px-4 pb-4 text-sm">
            <div>Where: {g.target_section}</div><div>Skills: {g.keywords_to_add.join(", ")}</div><div>{g.actionable_advice}</div>
          </div>
        </div>
      </div>
    </motion.div>
  );
}

export default function RoadmapView({ roadmap, onRestart }: { roadmap: Roadmap; onRestart: () => void }) {
  const s = roadmap.summary;
  const key = `nsf-progress:${s.target_profile}:${s.roadmap_duration}`;
  const [done, setDone] = useState<Set<string>>(new Set());
  useEffect(() => { try { setDone(new Set(JSON.parse(localStorage.getItem(key) || "[]"))); } catch { /* ignore */ } }, [key]);
  const toggle = (id: string) => setDone((prev) => {
    const n = new Set(prev);
    if (n.has(id)) n.delete(id); else n.add(id);
    try { localStorage.setItem(key, JSON.stringify([...n])); } catch { /* storage unavailable, keep in memory */ }
    return n;
  });
  const [calendarState, setCalendarState] = useState<"idle" | "busy" | "error">("idle");
  async function downloadCalendar() {
    setCalendarState("busy");
    try {
      const res = await fetch(`${API}/api/calendar`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ roadmap }),
      });
      if (!res.ok) throw new Error(`Request failed (${res.status})`);
      const url = URL.createObjectURL(await res.blob());
      const a = document.createElement("a");
      a.href = url;
      a.download = "career-roadmap.ics";
      a.click();
      URL.revokeObjectURL(url);
      setCalendarState("idle");
    } catch {
      setCalendarState("error");
    }
  }
  const totalMs = roadmap.phases.reduce((a, p) => a + p.milestones.length, 0);
  const kws = s.top_market_keywords;
  const have = kws.filter((k) => k.on_cv);
  const need = kws.filter((k) => !k.on_cv);
  const jobs = s.jobs_analyzed.global + s.jobs_analyzed.local;
  const sources = [s.data_sources.global_jobs, s.data_sources.local_jobs];
  const liveLocal = s.data_sources.local_jobs === "live" ? s.jobs_analyzed.local : 0;
  const liveGlobal = s.data_sources.global_jobs === "live" ? s.jobs_analyzed.global : 0;
  const marketNote = sources.every((src) => src === "cached")
    ? "Based on built-in market data for this role. Add a job-search API key for live listings."
    : sources.every((src) => src === "live")
      ? `Based on ${jobs} live job postings (${s.jobs_analyzed.local} local, ${s.jobs_analyzed.global} worldwide).`
      : `Based on ${liveLocal + liveGlobal} live ${liveLocal ? "local" : "worldwide"} job postings, plus built-in data for the ${liveLocal ? "worldwide" : "local"} market, where no live listings came back.`;

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="glass rounded-3xl p-6 md:p-8 relative overflow-hidden">
        <div className="absolute -top-24 -right-24 w-72 h-72 rounded-full bg-purple-500/20 blur-3xl" />
        <div className="relative">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-6 no-print">
            <span className="text-xs font-medium px-3 py-1 rounded-full bg-emerald-400/10 text-emerald-300 border border-emerald-400/30">Your personal plan is ready</span>
            <div className="flex gap-2">
              <button onClick={downloadCalendar} disabled={calendarState === "busy"} title="Phase start dates, milestone deadlines and CV-update reminders"
                className="chip chip-off flex items-center gap-1.5 !py-1.5">
                <CalendarPlus size={14} /> {calendarState === "busy" ? "Preparing…" : calendarState === "error" ? "Couldn't create calendar, try again" : "Add to calendar"}
              </button>
              <button onClick={() => window.print()} className="chip chip-off flex items-center gap-1.5 !py-1.5"><Download size={14} /> Save as PDF</button>
              <button onClick={onRestart} className="chip chip-off flex items-center gap-1.5 !py-1.5"><RotateCcw size={14} /> Start over</button>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-3 text-lg md:text-2xl font-semibold tracking-tight">
            <span className="text-slate-400">{s.current_profile}</span>
            <ArrowRight className="text-cyan-300" />
            <span className="gradient-text">{s.target_profile}</span>
          </div>
          <p className="text-slate-300 mt-4 max-w-3xl leading-relaxed">{s.rationale}</p>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mt-6">
            <div className="rounded-2xl bg-slate-950/40 border border-slate-800 p-4 flex items-center gap-3">
              <div className="w-11 h-11 rounded-xl bg-cyan-400/15 text-cyan-300 grid place-items-center"><Clock size={20} /></div>
              <div><div className="text-2xl font-bold">{s.roadmap_duration}</div><div className="text-xs text-slate-500">at your own pace</div></div>
            </div>
            <div className="rounded-2xl bg-slate-950/40 border border-slate-800 p-4 flex items-center gap-3">
              <div className="w-11 h-11 rounded-xl bg-amber-400/15 text-amber-300 grid place-items-center"><Wallet size={20} /></div>
              <div><div className="text-2xl font-bold">{s.estimated_cost}</div><div className="text-xs text-slate-500">estimated total cost</div></div>
            </div>
            <div className="rounded-2xl bg-slate-950/40 border border-slate-800 p-4 flex items-center gap-3">
              <div className="relative">
                <Ring value={have.length} total={kws.length} />
                <div className="absolute inset-0 grid place-items-center text-sm font-bold">{have.length}/{kws.length}</div>
              </div>
              <div><div className="font-semibold">Top skills you have</div><div className="text-xs text-slate-500">out of the most requested</div></div>
            </div>
          </div>
        </div>
      </motion.div>

      <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="glass rounded-3xl p-6 md:p-8">
        <h2 className="text-xl font-semibold tracking-tight">What employers are looking for</h2>
        <p className="text-sm text-slate-400 mt-1">The bar shows how often each skill appears in job postings for this role. {marketNote}</p>
        <div className="grid md:grid-cols-2 gap-6 mt-5">
          {[{ title: "You already have", list: have, color: "emerald" }, { title: "Worth learning next", list: need, color: "amber" }].map((col) => (
            <div key={col.title}>
              <div className={`text-sm font-medium mb-3 flex items-center gap-2 ${col.color === "emerald" ? "text-emerald-300" : "text-amber-300"}`}>
                <span className={`w-2 h-2 rounded-full ${col.color === "emerald" ? "bg-emerald-400" : "bg-amber-400"}`} />{col.title} ({col.list.length})
              </div>
              <div className="space-y-2">
                {col.list.length === 0 && <div className="text-sm text-slate-500">Nothing here yet. Your plan will change that!</div>}
                {col.list.map((k, i) => (
                  <motion.div key={`${k.keyword}-${i}`} initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.03 }}>
                    <div className="flex justify-between text-sm mb-1"><span className="text-slate-200">{k.keyword}</span><span className="text-slate-500 text-xs">{k.frequency_pct}%</span></div>
                    <div className="h-1.5 rounded-full bg-slate-800 overflow-hidden">
                      <motion.div className={`h-full rounded-full ${col.color === "emerald" ? "bg-emerald-400" : "bg-gradient-to-r from-amber-400 to-orange-400"}`}
                        initial={{ width: 0 }} animate={{ width: `${k.frequency_pct}%` }} transition={{ duration: 0.8, delay: i * 0.03 }} />
                    </div>
                  </motion.div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </motion.div>

      <div className="flex flex-wrap items-end justify-between gap-3 pt-4">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight">Your step-by-step plan</h2>
          <p className="text-sm text-slate-400 mt-1">Tick things off as you go. Your progress is saved on this device.</p>
        </div>
        <div className="text-sm text-slate-300 flex items-center gap-3 no-print">
          <div className="w-40 h-2 rounded-full bg-slate-800 overflow-hidden">
            <motion.div className="h-full bg-gradient-to-r from-cyan-400 to-emerald-400" animate={{ width: `${(done.size / Math.max(totalMs, 1)) * 100}%` }} />
          </div>
          {Math.round((done.size / Math.max(totalMs, 1)) * 100)}% complete
        </div>
      </div>

      <div className="relative space-y-6">
        <div className="absolute left-[19px] top-4 bottom-4 w-0.5 bg-gradient-to-b from-cyan-400 via-purple-500 to-transparent" />
        {roadmap.phases.map((p, i) => <PhaseCard key={p.phase_number} p={p} i={i} done={done} toggle={toggle} />)}
      </div>

      <div className="text-center text-sm text-slate-500 py-10">You&apos;ve got this. Come back any time to tick off progress.</div>
    </div>
  );
}
