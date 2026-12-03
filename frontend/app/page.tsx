"use client";
import { useMemo, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Upload, Sparkles, FileText, AlertTriangle, ArrowRight, ArrowLeft, Search, MapPin, Wallet, Hammer, GraduationCap, Shuffle,
  Target, User, FileUp, X, Waves, Check,
} from "lucide-react";
import { ROLES, LEVELS, COMPANY_TYPES, WORK_MODES, HOURS, BUDGETS, LEARNING_STYLES, LOCATIONS, Prefs, Roadmap, StepState } from "@/lib/taxonomy";
import Select from "@/components/Select";
import Loading from "@/components/Loading";
import RoadmapView from "@/components/RoadmapView";
import { API } from "@/lib/api";

const initialSteps = (): StepState[] => [1, 2, 3, 4].map(() => ({ status: "idle", message: "" }));
const STYLE_ICONS: Record<string, typeof Hammer> = { "Learn by building": Hammer, "Guided courses": GraduationCap, "A bit of both": Shuffle };
const WIZARD = [
  { title: "Your goal", icon: Target },
  { title: "About you", icon: User },
  { title: "Your CV", icon: FileUp },
];

function Field({ label, hint, children }: { label: string; hint?: string; children: React.ReactNode }) {
  return (
    <div className="space-y-2.5">
      <div><div className="label">{label}</div>{hint && <div className="sublabel">{hint}</div>}</div>
      {children}
    </div>
  );
}

function Chips({ options, value, onChange }: { options: string[]; value: string; onChange: (v: string) => void }) {
  return (
    <div className="flex flex-wrap gap-2">
      {options.map((o) => <button key={o} type="button" onClick={() => onChange(o)} className={`chip ${value === o ? "chip-on" : "chip-off"}`}>{o}</button>)}
    </div>
  );
}

export default function Home() {
  const [prefs, setPrefs] = useState<Prefs>({
    target_track: "", target_level: "Mid-Level", company_tier: "No preference", country: "United Kingdom", city: "London",
    work_mode: "Open to anything", hours_per_week: "5–10 hrs/week", budget: "Up to $250", learning_style: "A bit of both",
  });
  const [wizard, setWizard] = useState(0);
  const [dir, setDir] = useState(1);
  const [roleQuery, setRoleQuery] = useState("");
  const [roleCat, setRoleCat] = useState("All");
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [view, setView] = useState<"wizard" | "running" | "done">("wizard");
  const [steps, setSteps] = useState<StepState[]>(initialSteps());
  const [error, setError] = useState<string | null>(null);
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const set = (k: keyof Prefs) => (v: string) => setPrefs((p) => ({ ...p, [k]: v }));

  const roles = useMemo(() => {
    const q = roleQuery.trim().toLowerCase();
    return Object.entries(ROLES).flatMap(([cat, rs]) => rs.map((r) => ({ cat, r })))
      .filter(({ cat, r }) => (roleCat === "All" || cat === roleCat) && (!q || r.toLowerCase().includes(q) || cat.toLowerCase().includes(q)));
  }, [roleQuery, roleCat]);

  const locationGroups = useMemo(() => Object.entries(LOCATIONS).map(([country, cities]) => ({
    label: country, options: cities.map((c) => ({ value: `${country}|${c}`, label: country === "Anywhere" ? c : `${c}, ${country}` })),
  })), []);

  const canNext = wizard === 0 ? !!prefs.target_track : true;
  const go = (n: number) => { setDir(n > wizard ? 1 : -1); setWizard(n); setError(null); };

  async function generate(useSample: boolean) {
    setError(null); setRoadmap(null); setSteps(initialSteps());
    if (!useSample && !file) { setError("Add your CV first, or try the example CV to see how it works."); return; }
    setView("running");
    const fd = new FormData();
    fd.append("preferences", JSON.stringify(prefs));
    fd.append("use_sample", String(useSample));
    if (!useSample && file) fd.append("cv", file);
    try {
      const res = await fetch(`${API}/api/roadmap`, { method: "POST", body: fd });
      if (!res.ok || !res.body) throw new Error(`Request failed (${res.status})`);
      let finished = false;
      const reader = res.body.getReader();
      const dec = new TextDecoder();
      let buf = "";
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        const parts = buf.split("\n\n");
        buf = parts.pop() || "";
        for (const part of parts) {
          const line = part.trim();
          if (!line.startsWith("data:")) continue;
          const ev = JSON.parse(line.slice(5));
          if (ev.type === "step") setSteps((s) => s.map((x, i) => (i === ev.step - 1 ? { status: ev.status, message: ev.message } : x)));
          if (ev.type === "result") { finished = true; setRoadmap(ev.data); setTimeout(() => { setView("done"); window.scrollTo({ top: 0 }); }, 900); }
          if (ev.type === "validation_error" || ev.type === "error") { finished = true; setError(ev.message); setView("wizard"); setWizard(2); }
        }
      }
      if (!finished) throw new Error("Stream ended early");
    } catch {
      setError("Something went wrong while building your plan. Please check the backend is running and try again.");
      setView("wizard");
      setWizard(2);
    }
  }

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault(); setDragging(false);
    const f = e.dataTransfer.files?.[0];
    if (f) setFile(f);
  };

  return (
    <main className="max-w-5xl mx-auto px-5 py-8 min-h-screen">
      <header className="flex items-center justify-between mb-10 no-print">
        <button onClick={() => { setView("wizard"); setWizard(0); }} className="flex items-center gap-2.5 group">
          <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-cyan-400 to-purple-500 grid place-items-center shadow-[0_0_24px_rgba(168,85,247,0.35)] group-hover:rotate-6 transition">
            <Waves size={20} className="text-slate-950" />
          </div>
          <div className="text-left">
            <div className="font-semibold text-lg leading-none tracking-tight">No Strong Feelings</div>
            <div className="text-xs text-slate-500 mt-0.5">Your next tech role, mapped out</div>
          </div>
        </button>
      </header>

      <AnimatePresence mode="wait">
        {view === "wizard" && (
          <motion.div key="wizard" initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -12 }}>
            {wizard === 0 && (
              <div className="text-center mb-10">
                <motion.h1 initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="text-4xl md:text-5xl font-bold tracking-tight leading-tight">
                  Know exactly how to get<br />to your <span className="gradient-text">dream tech role</span>.
                </motion.h1>
                <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.15 }} className="text-slate-400 mt-4 max-w-xl mx-auto">
                  Tell us where you want to go and share your CV. We&apos;ll show you which skills employers want, what you already have,
                  and a step-by-step plan to close the gap.
                </motion.p>
              </div>
            )}

            {/* Progress */}
            <div className="flex items-center justify-center gap-2 mb-6">
              {WIZARD.map((w, i) => {
                const Icon = w.icon;
                const state = i < wizard ? "done" : i === wizard ? "now" : "next";
                return (
                  <div key={w.title} className="flex items-center gap-2">
                    <button type="button" onClick={() => (i < wizard || (i > wizard && canNext && i - wizard === 1)) && go(i)}
                      className={`flex items-center gap-2 px-3.5 py-2 rounded-full text-sm transition ${state === "now" ? "bg-cyan-400/15 text-cyan-200 border border-cyan-400/50" : state === "done" ? "text-emerald-300 border border-emerald-400/30" : "text-slate-500 border border-slate-800"}`}>
                      {state === "done" ? <Check size={14} /> : <Icon size={14} />}{w.title}
                    </button>
                    {i < WIZARD.length - 1 && <div className={`w-8 h-px ${i < wizard ? "bg-emerald-400/50" : "bg-slate-800"}`} />}
                  </div>
                );
              })}
            </div>

            <div className="glass rounded-3xl p-6 md:p-8 overflow-visible">
              <AnimatePresence mode="wait" custom={dir}>
                <motion.div key={wizard} custom={dir} initial={{ opacity: 0, x: 30 * dir }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -30 * dir }} transition={{ duration: 0.25 }} className="space-y-8">
                  {wizard === 0 && (
                    <>
                      <Field label="What role are you aiming for?" hint="Search or browse. You can always change it later.">
                        <div className="flex items-center gap-2 rounded-xl border border-slate-700/70 bg-slate-900/50 px-4 py-3 focus-within:border-cyan-400 transition">
                          <Search size={16} className="text-slate-500" />
                          <input value={roleQuery} onChange={(e) => setRoleQuery(e.target.value)} placeholder="e.g. Data Engineer, UX Designer, DevOps…"
                            className="flex-1 bg-transparent outline-none text-sm placeholder:text-slate-600" />
                          {roleQuery && <button onClick={() => setRoleQuery("")}><X size={14} className="text-slate-500" /></button>}
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {["All", ...Object.keys(ROLES)].map((c) => (
                            <button key={c} onClick={() => setRoleCat(c)}
                              className={`shrink-0 px-3 py-1.5 rounded-full text-xs transition ${roleCat === c ? "bg-white text-slate-900 font-medium" : "text-slate-400 hover:text-white bg-slate-800/50"}`}>{c}</button>
                          ))}
                        </div>
                        <motion.div layout className="grid grid-cols-2 md:grid-cols-3 gap-2 max-h-72 overflow-y-auto scroll-thin pr-1">
                          {roles.map(({ cat, r }) => (
                            <motion.button layout key={r} type="button" onClick={() => set("target_track")(r)}
                              className={`chip ${prefs.target_track === r ? "chip-on" : "chip-off"}`}>
                              <div className="font-medium leading-snug">{r}</div>
                              <div className="text-[11px] text-slate-500 mt-0.5">{cat}</div>
                            </motion.button>
                          ))}
                          {roles.length === 0 && <div className="col-span-full text-sm text-slate-500 py-6 text-center">No roles match “{roleQuery}”.</div>}
                        </motion.div>
                      </Field>
                      <Field label="What level?"><Chips options={LEVELS} value={prefs.target_level} onChange={set("target_level")} /></Field>
                      <Field label="Where would you like to work?">
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                          {COMPANY_TYPES.map((c) => (
                            <button key={c.value} type="button" onClick={() => set("company_tier")(c.value)}
                              className={`card-opt ${prefs.company_tier === c.value ? "border-cyan-400 bg-cyan-400/10" : "border-slate-700/70 bg-slate-900/40 hover:border-cyan-400/50"}`}>
                              <div className="text-sm font-medium">{c.value}</div>
                              <div className="text-[11px] text-slate-500 mt-1 leading-snug">{c.hint}</div>
                            </button>
                          ))}
                        </div>
                      </Field>
                    </>
                  )}

                  {wizard === 1 && (
                    <>
                      <div className="grid md:grid-cols-2 gap-6">
                        <Field label="Where are you looking?" hint="We'll match your plan to employers there and remote roles worldwide.">
                          <Select searchable icon={<MapPin size={16} />} value={`${prefs.country}|${prefs.city}`} groups={locationGroups}
                            onChange={(v) => { const [country, city] = v.split("|"); setPrefs((p) => ({ ...p, country, city })); }} />
                        </Field>
                        <Field label="What's your learning budget?" hint="Total you're happy to spend over the whole plan.">
                          <Select icon={<Wallet size={16} />} value={prefs.budget} groups={[{ options: BUDGETS.map((b) => ({ value: b, label: b })) }]} onChange={set("budget")} />
                        </Field>
                      </div>
                      <Field label="How do you like to work?"><Chips options={WORK_MODES} value={prefs.work_mode} onChange={set("work_mode")} /></Field>
                      <Field label="How much time can you give each week?">
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                          {HOURS.map((h) => (
                            <button key={h.value} type="button" onClick={() => set("hours_per_week")(h.value)}
                              className={`card-opt ${prefs.hours_per_week === h.value ? "border-cyan-400 bg-cyan-400/10" : "border-slate-700/70 bg-slate-900/40 hover:border-cyan-400/50"}`}>
                              <div className="font-semibold">{h.label}</div>
                              <div className="text-xs text-slate-400 mt-0.5">{h.hint}</div>
                            </button>
                          ))}
                        </div>
                      </Field>
                      <Field label="How do you learn best?">
                        <div className="grid md:grid-cols-3 gap-2">
                          {LEARNING_STYLES.map((s) => {
                            const Icon = STYLE_ICONS[s.value] || Shuffle;
                            const on = prefs.learning_style === s.value;
                            return (
                              <button key={s.value} type="button" onClick={() => set("learning_style")(s.value)}
                                className={`card-opt flex gap-3 ${on ? "border-cyan-400 bg-cyan-400/10" : "border-slate-700/70 bg-slate-900/40 hover:border-cyan-400/50"}`}>
                                <div className={`w-10 h-10 shrink-0 rounded-xl grid place-items-center ${on ? "bg-cyan-400/20 text-cyan-200" : "bg-slate-800 text-slate-400"}`}><Icon size={18} /></div>
                                <div><div className="font-medium text-sm">{s.value}</div><div className="text-xs text-slate-400 mt-0.5 leading-snug">{s.hint}</div></div>
                              </button>
                            );
                          })}
                        </div>
                      </Field>
                    </>
                  )}

                  {wizard === 2 && (
                    <>
                      <Field label="Add your CV" hint="PDF or Word. We only use it to build your plan and never store it.">
                        <input ref={fileRef} type="file" accept=".pdf,.docx" className="hidden" onChange={(e) => setFile(e.target.files?.[0] || null)} />
                        <div onClick={() => fileRef.current?.click()} onDragOver={(e) => { e.preventDefault(); setDragging(true); }} onDragLeave={() => setDragging(false)} onDrop={onDrop}
                          className={`cursor-pointer rounded-2xl border-2 border-dashed p-10 text-center transition ${dragging ? "border-cyan-400 bg-cyan-400/10 scale-[1.01]" : file ? "border-emerald-400/60 bg-emerald-400/5" : "border-slate-700 hover:border-cyan-400/60"}`}>
                          <motion.div animate={{ y: dragging ? -4 : 0 }} className="flex flex-col items-center gap-3">
                            <div className={`w-14 h-14 rounded-2xl grid place-items-center ${file ? "bg-emerald-400/15 text-emerald-300" : "bg-slate-800 text-slate-400"}`}>
                              {file ? <FileText size={24} /> : <Upload size={24} />}
                            </div>
                            {file ? (
                              <div><div className="font-medium">{file.name}</div><div className="text-xs text-slate-500 mt-1">Looks good! Click to choose a different file.</div></div>
                            ) : (
                              <div><div className="font-medium">Drop your CV here or click to browse</div><div className="text-xs text-slate-500 mt-1">PDF or DOCX</div></div>
                            )}
                          </motion.div>
                        </div>
                      </Field>
                      <div className="rounded-2xl bg-slate-900/50 border border-slate-800 p-4 text-sm">
                        <div className="text-xs uppercase tracking-wider text-slate-500 mb-2">Your plan will target</div>
                        <div className="flex flex-wrap gap-2">
                          {[`${prefs.target_level} ${prefs.target_track}`, prefs.company_tier, prefs.country === "Anywhere" ? prefs.city : `${prefs.city}, ${prefs.country}`,
                            prefs.work_mode, HOURS.find((h) => h.value === prefs.hours_per_week)?.hint || "", prefs.budget, prefs.learning_style].map((t) => (
                            <span key={t} className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 text-xs">{t}</span>
                          ))}
                        </div>
                      </div>
                      {error && (
                        <div className="flex gap-2 text-sm text-amber-200 bg-amber-500/10 border border-amber-500/30 rounded-xl p-3.5"><AlertTriangle size={16} className="shrink-0 mt-0.5" />{error}</div>
                      )}
                      <div className="flex flex-col sm:flex-row gap-3">
                        <motion.button whileHover={{ scale: 1.01 }} whileTap={{ scale: 0.99 }} onClick={() => generate(false)}
                          className="flex-1 py-3.5 rounded-xl font-semibold bg-gradient-to-r from-cyan-400 to-purple-500 text-slate-950 flex items-center justify-center gap-2 shadow-[0_0_30px_rgba(34,211,238,0.25)]">
                          <Sparkles size={18} /> Build my plan
                        </motion.button>
                        <button onClick={() => generate(true)} className="sm:w-56 py-3.5 rounded-xl text-sm border border-slate-700 text-slate-300 hover:border-cyan-400/60 hover:text-white transition">
                          Try with an example CV
                        </button>
                      </div>
                    </>
                  )}
                </motion.div>
              </AnimatePresence>

              <div className="flex items-center justify-between mt-8 pt-6 border-t border-slate-800/80">
                <button onClick={() => go(wizard - 1)} className={`flex items-center gap-1.5 text-sm text-slate-400 hover:text-white transition ${wizard === 0 ? "invisible" : ""}`}>
                  <ArrowLeft size={16} /> Back
                </button>
                {wizard < 2 && (
                  <motion.button whileHover={canNext ? { x: 2 } : {}} onClick={() => canNext && go(wizard + 1)} disabled={!canNext}
                    className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold transition ${canNext ? "bg-white text-slate-900 hover:bg-cyan-100" : "bg-slate-800 text-slate-500 cursor-not-allowed"}`}>
                    {wizard === 0 && !prefs.target_track ? "Pick a role to continue" : "Continue"} <ArrowRight size={16} />
                  </motion.button>
                )}
              </div>
            </div>
          </motion.div>
        )}

        {view === "running" && (
          <motion.div key="run" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <Loading steps={steps} role={prefs.target_track} />
          </motion.div>
        )}

        {view === "done" && roadmap && (
          <motion.div key="done" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <RoadmapView roadmap={roadmap} onRestart={() => { setView("wizard"); setWizard(0); }} />
          </motion.div>
        )}
      </AnimatePresence>
    </main>
  );
}
