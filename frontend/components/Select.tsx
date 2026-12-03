"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown, Search, Check } from "lucide-react";

export type Group = { label?: string; options: { value: string; label: string }[] };

export default function Select({ value, onChange, groups, placeholder = "Select…", searchable = false, icon }: {
  value: string; onChange: (v: string) => void; groups: Group[]; placeholder?: string; searchable?: boolean; icon?: React.ReactNode;
}) {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const ref = useRef<HTMLDivElement>(null);
  const selected = groups.flatMap((g) => g.options).find((o) => o.value === value);

  useEffect(() => { if (!open) setQ(""); }, [open]);

  useEffect(() => {
    const close = (e: MouseEvent) => { if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false); };
    const esc = (e: KeyboardEvent) => { if (e.key === "Escape") setOpen(false); };
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", esc);
    return () => { document.removeEventListener("mousedown", close); document.removeEventListener("keydown", esc); };
  }, []);

  const filtered = useMemo(() => {
    const s = q.trim().toLowerCase();
    if (!s) return groups;
    return groups
      .map((g) => ({ ...g, options: g.options.filter((o) => o.label.toLowerCase().includes(s) || (g.label || "").toLowerCase().includes(s)) }))
      .filter((g) => g.options.length);
  }, [q, groups]);

  return (
    <div ref={ref} className={`relative ${open ? "z-50" : "z-10"}`}>
      <button type="button" onClick={() => setOpen(!open)}
        className={`w-full flex items-center gap-3 rounded-xl border px-4 py-3 text-left transition bg-slate-900/50 ${open ? "border-cyan-400 shadow-[0_0_18px_rgba(34,211,238,0.2)]" : "border-slate-700/70 hover:border-cyan-400/60"}`}>
        {icon && <span className="text-cyan-300">{icon}</span>}
        <span className={`flex-1 truncate ${selected ? "text-slate-100" : "text-slate-500"}`}>{selected?.label || placeholder}</span>
        <ChevronDown size={16} className={`text-slate-400 transition ${open ? "rotate-180" : ""}`} />
      </button>
      <AnimatePresence>
        {open && (
          <motion.div initial={{ opacity: 0, y: -6, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: -6, scale: 0.98 }}
            transition={{ duration: 0.15 }}
            className="absolute z-50 mt-2 w-full rounded-xl border border-slate-700 bg-[#0b1020] shadow-2xl shadow-black/60 overflow-hidden">
            {searchable && (
              <div className="flex items-center gap-2 px-3 py-2.5 border-b border-slate-800">
                <Search size={14} className="text-slate-500" />
                <input autoFocus value={q} onChange={(e) => setQ(e.target.value)} placeholder="Type to search…"
                  className="flex-1 bg-transparent outline-none text-sm placeholder:text-slate-600" />
              </div>
            )}
            <div className="max-h-72 overflow-y-auto scroll-thin py-1">
              {filtered.length === 0 && <div className="px-4 py-6 text-center text-sm text-slate-500">No matches</div>}
              {filtered.map((g, gi) => (
                <div key={gi}>
                  {g.label && <div className="px-4 pt-2.5 pb-1 text-[11px] uppercase tracking-wider text-slate-500 sticky top-0 bg-[#0b1020]">{g.label}</div>}
                  {g.options.map((o) => (
                    <button key={o.value} type="button" onClick={() => { onChange(o.value); setOpen(false); setQ(""); }}
                      className={`w-full flex items-center justify-between px-4 py-2 text-sm text-left hover:bg-cyan-400/10 ${o.value === value ? "text-cyan-300" : "text-slate-200"}`}>
                      {o.label}{o.value === value && <Check size={14} />}
                    </button>
                  ))}
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
