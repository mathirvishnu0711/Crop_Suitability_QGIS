import { useState, useRef, useEffect, useCallback } from "react";
import { createPortal } from "react-dom";
import { AnimatePresence, motion, type Transition, type Variants } from "framer-motion";
import { api } from "../../api/client";
import type { CropBotMessage, CropBotResponse } from "../../types/api";
import { useReducedMotion } from "../../hooks/useReducedMotion";

interface CropBotPanelProps {
  cellId: number | null;
  lat: number | null;
  lon: number | null;
}

const DRAWER_WIDTH = 440;

const SPRING_TRANSITION: Transition = { type: "spring", stiffness: 380, damping: 38, mass: 0.8 };
const INSTANT_TRANSITION: Transition = { duration: 0.01 };
const EXIT_TRANSITION: Transition   = { duration: 0.22, ease: [0.4, 0, 0.6, 1] as [number,number,number,number] };

export function CropBotPanel({ cellId, lat, lon }: CropBotPanelProps) {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<CropBotMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const reducedMotion = useReducedMotion();

  useEffect(() => {
    if (messages.length > 0 || loading) {
      messagesEndRef.current?.scrollIntoView({ behavior: reducedMotion ? "instant" : "smooth" });
    }
  }, [messages, loading, reducedMotion]);

  useEffect(() => {
    if (open) {
      const t = setTimeout(() => inputRef.current?.focus(), 200);
      return () => clearTimeout(t);
    }
  }, [open]);

  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim() || loading) return;
    const userMsg: CropBotMessage = {
      role: "user",
      content: text.trim(),
      cell_id: cellId ?? undefined,
      timestamp: Date.now(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);
    setError(null);
    try {
      const res: CropBotResponse = await api.cropbotChat("demo", text.trim());
      const botMsg: CropBotMessage = {
        role: "assistant",
        content: res.answer,
        cell_id: res.context_cell_id ?? undefined,
        intent: res.intent,
        facts: res.facts,
        basis: res.basis,
        suggested_questions: res.suggested_questions,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to get response");
    } finally {
      setLoading(false);
    }
  }, [cellId, loading]);

  const handleClear = useCallback(async () => {
    await api.cropbotClear("demo").catch(() => {});
    setMessages([]);
    setError(null);
  }, []);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage(input);
    }
  };

  // Drawer variants — avoid conditional object union by building each branch
  const drawerVariants: Variants = reducedMotion
    ? {
        hidden:  { x: 0,               opacity: 0 },
        visible: { x: 0,               opacity: 1 },
        exit:    { x: 0,               opacity: 0 },
      }
    : {
        hidden:  { x: DRAWER_WIDTH + 20, opacity: 0 },
        visible: { x: 0,                 opacity: 1 },
        exit:    { x: DRAWER_WIDTH + 20, opacity: 0 },
      };

  const drawerTransitions = {
    visible: reducedMotion ? INSTANT_TRANSITION : SPRING_TRANSITION,
    exit:    reducedMotion ? INSTANT_TRANSITION : EXIT_TRANSITION,
  };

  // Launcher button
  const btnVariants: Variants = reducedMotion
    ? { hidden: { opacity: 0 }, visible: { opacity: 1 }, exit: { opacity: 0 } }
    : { hidden: { scale: 0.7, opacity: 0 }, visible: { scale: 1, opacity: 1 }, exit: { scale: 0.7, opacity: 0 } };

  return createPortal(
    <>
      {/* ── Floating launcher button ── */}
      <AnimatePresence>
        {!open && (
          <motion.button
            key="cropbot-launcher"
            variants={btnVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            transition={reducedMotion ? INSTANT_TRANSITION : { type: "spring", stiffness: 400, damping: 25 } as Transition}
            onClick={() => setOpen(true)}
            id="cropbot-launcher"
            aria-label="Open CropBot agricultural assistant"
            title="Open CropBot"
            style={{
              position: "fixed", bottom: 24, right: 24, zIndex: 5000,
              width: 52, height: 52, borderRadius: "50%",
              background: "linear-gradient(135deg, var(--col-crop) 0%, var(--col-crop-light) 100%)",
              color: "#fff", border: "none",
              boxShadow: "0 4px 20px rgba(45, 154, 95, 0.45), 0 2px 6px rgba(0,0,0,0.15)",
              display: "flex", alignItems: "center", justifyContent: "center",
              fontSize: 22, cursor: "pointer",
            }}
            whileHover={reducedMotion ? {} : { scale: 1.08, boxShadow: "0 6px 24px rgba(45, 154, 95, 0.55)" }}
            whileTap={reducedMotion ? {} : { scale: 0.94 }}
          >
            💬
          </motion.button>
        )}
      </AnimatePresence>

      {/* ── Right-side drawer ── */}
      <AnimatePresence>
        {open && (
          <motion.div
            key="cropbot-drawer"
            variants={drawerVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            transition={drawerTransitions.visible}
            aria-label="CropBot agricultural assistant"
            style={{
              position: "fixed",
              top: 56,
              right: 16,
              bottom: 16,
              zIndex: 5000,
              width: DRAWER_WIDTH,
              maxWidth: "calc(100vw - 32px)",
              display: "flex",
              flexDirection: "column",
              boxSizing: "border-box",
              minHeight: 0,
              background: "#fafaf8",
              border: "1px solid var(--col-border)",
              borderRadius: 16,
              boxShadow: "0 8px 32px rgba(13, 51, 33, 0.14), 0 2px 8px rgba(0,0,0,0.06)",
              overflow: "hidden",
            }}
          >
            {/* ── Header ── */}
            <div style={{
              width: "100%", boxSizing: "border-box",
              background: "var(--col-forest)", color: "#fff",
              padding: "12px 16px",
              display: "flex", alignItems: "center", justifyContent: "space-between",
              flexShrink: 0, borderBottom: "1px solid var(--col-nav-border)",
            }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <div style={{
                  width: 32, height: 32, borderRadius: 8, flexShrink: 0,
                  background: "linear-gradient(135deg, var(--col-crop) 0%, var(--col-crop-light) 100%)",
                  display: "flex", alignItems: "center", justifyContent: "center", fontSize: 15,
                }}>
                  🌱
                </div>
                <div>
                  <div style={{ fontSize: 13, fontWeight: 700, color: "#c8e6d6", lineHeight: 1.2 }}>CropBot</div>
                  <div style={{ fontSize: 10, color: "var(--col-nav-icon)", lineHeight: 1.2 }}>
                    {cellId
                      ? `Cell ${cellId} · ${lat?.toFixed(3)}°N, ${lon?.toFixed(3)}°E`
                      : "No location selected — select a map cell first"}
                  </div>
                </div>
              </div>

              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <button
                  onClick={handleClear}
                  id="cropbot-clear"
                  style={{
                    fontSize: 11, fontWeight: 600, color: "var(--col-nav-icon)",
                    background: "transparent", border: "none", cursor: "pointer",
                    padding: "4px 8px", borderRadius: 6, transition: "color 0.15s, background 0.15s",
                  }}
                  onMouseEnter={(e) => {
                    const el = e.currentTarget as HTMLButtonElement;
                    el.style.color = "#c8e6d6";
                    el.style.background = "rgba(255,255,255,0.08)";
                  }}
                  onMouseLeave={(e) => {
                    const el = e.currentTarget as HTMLButtonElement;
                    el.style.color = "var(--col-nav-icon)";
                    el.style.background = "transparent";
                  }}
                >
                  Clear
                </button>
                <button
                  onClick={() => setOpen(false)}
                  id="cropbot-close"
                  aria-label="Close CropBot"
                  style={{
                    width: 28, height: 28, borderRadius: 6, border: "none", cursor: "pointer",
                    background: "rgba(255,255,255,0.06)",
                    display: "flex", alignItems: "center", justifyContent: "center",
                    fontSize: 16, color: "var(--col-nav-icon)", transition: "background 0.15s, color 0.15s",
                  }}
                  onMouseEnter={(e) => {
                    const el = e.currentTarget as HTMLButtonElement;
                    el.style.background = "rgba(255,255,255,0.14)";
                    el.style.color = "#fff";
                  }}
                  onMouseLeave={(e) => {
                    const el = e.currentTarget as HTMLButtonElement;
                    el.style.background = "rgba(255,255,255,0.06)";
                    el.style.color = "var(--col-nav-icon)";
                  }}
                >
                  ×
                </button>
              </div>
            </div>

            {/* ── Context strip ── */}
            {cellId && (
              <div style={{
                width: "100%", boxSizing: "border-box",
                background: "var(--col-crop-muted)",
                borderBottom: "1px solid var(--col-crop-subtle)",
                padding: "6px 16px",
                display: "flex", alignItems: "center", gap: 6,
                flexShrink: 0,
              }}>
                <div style={{ width: 6, height: 6, borderRadius: "50%", background: "var(--col-crop)", flexShrink: 0 }} />
                <span style={{ fontSize: 11, fontWeight: 600, color: "var(--col-crop)" }}>Cell {cellId}</span>
                {lat !== null && lon !== null && (
                  <span style={{ fontSize: 11, color: "var(--col-text-3)" }}>
                    · {lat.toFixed(4)}°N, {lon.toFixed(4)}°E
                  </span>
                )}
              </div>
            )}

            {/* ── Message area (only this scrolls) ── */}
            <div style={{
              width: "100%", boxSizing: "border-box",
              flex: 1, overflowY: "auto", overflowX: "hidden",
              padding: "12px 14px",
              display: "flex", flexDirection: "column", gap: 10,
              minHeight: 0,
              scrollbarWidth: "thin",
              scrollbarColor: "var(--col-border) transparent",
            }}>
              {messages.length === 0 && !loading && (
                <div style={{
                  textAlign: "center", color: "var(--col-text-4)",
                  fontSize: 12.5, padding: "32px 24px", lineHeight: 1.55,
                }}>
                  <div style={{ fontSize: 28, marginBottom: 10 }}>🌱</div>
                  Ask me about crop suitability, seasonal conditions,
                  or improvement strategies for the selected location.
                </div>
              )}

              {messages.map((msg, i) => (
                <div key={i} style={{ width: "100%", boxSizing: "border-box", display: "flex", justifyContent: msg.role === "user" ? "flex-end" : "flex-start" }}>
                  <div style={{
                    boxSizing: "border-box",
                    maxWidth: "86%",
                    borderRadius: msg.role === "user" ? "14px 14px 4px 14px" : "14px 14px 14px 4px",
                    padding: "9px 13px", fontSize: 13, lineHeight: 1.5,
                    background: msg.role === "user"
                      ? "linear-gradient(135deg, var(--col-forest-mid) 0%, var(--col-forest-light) 100%)"
                      : "#fff",
                    color: msg.role === "user" ? "#d1f0df" : "var(--col-text)",
                    border: msg.role === "user" ? "none" : "1px solid var(--col-border-light)",
                    boxShadow: "0 1px 3px rgba(0,0,0,0.06)",
                    wordBreak: "break-word", overflowWrap: "break-word",
                  }}>
                    <div style={{ whiteSpace: "pre-wrap" }}>{msg.content}</div>

                    {msg.role === "assistant" && msg.cell_id && (
                      <div style={{ fontSize: 10, color: "var(--col-text-4)", marginTop: 5 }}>
                        Answered for Cell {msg.cell_id}
                        {msg.basis && msg.basis.length > 0 && (
                          <span style={{ marginLeft: 4 }}>· {msg.basis.join(", ")}</span>
                        )}
                      </div>
                    )}

                    {msg.role === "assistant" && msg.suggested_questions && msg.suggested_questions.length > 0 && (
                      <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 5 }}>
                        {msg.suggested_questions.map((sq, j) => (
                          <button
                            key={j}
                            onClick={() => sendMessage(sq)}
                            style={{
                              fontSize: 11,
                              background: "var(--col-crop-muted)", border: "1px solid var(--col-crop-subtle)",
                              color: "var(--col-crop)", borderRadius: 99, padding: "3px 10px",
                              cursor: "pointer", fontFamily: "var(--font-sans)", fontWeight: 500,
                              transition: "background 0.15s",
                              wordBreak: "break-word", maxWidth: "100%",
                            }}
                            onMouseEnter={(e) => { (e.currentTarget as HTMLButtonElement).style.background = "var(--col-crop-subtle)"; }}
                            onMouseLeave={(e) => { (e.currentTarget as HTMLButtonElement).style.background = "var(--col-crop-muted)"; }}
                          >
                            {sq}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div style={{ display: "flex", justifyContent: "flex-start" }}>
                  <div style={{
                    background: "#fff", border: "1px solid var(--col-border-light)",
                    borderRadius: "14px 14px 14px 4px", padding: "10px 14px",
                    display: "flex", alignItems: "center", gap: 6,
                  }}>
                    <div style={{
                      width: 12, height: 12,
                      border: "2px solid var(--col-border)", borderTopColor: "var(--col-crop)",
                      borderRadius: "50%", animation: "spin 0.7s linear infinite",
                    }} />
                    <span style={{ fontSize: 12.5, color: "var(--col-text-3)" }}>Thinking…</span>
                  </div>
                </div>
              )}

              {error && (
                <div style={{
                  background: "#fff5f5", border: "1px solid #fecaca",
                  borderRadius: 10, padding: "9px 13px",
                  fontSize: 12.5, color: "#b91c1c",
                }}>
                  {error}
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* ── Composer (pinned to bottom) ── */}
            <div style={{
              width: "100%", boxSizing: "border-box",
              borderTop: "1px solid var(--col-border-light)",
              padding: "10px 12px", flexShrink: 0, background: "#fff",
            }}>
              <div style={{ width: "100%", boxSizing: "border-box", display: "flex", alignItems: "center", gap: 8 }}>
                <input
                  ref={inputRef}
                  id="cropbot-input"
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder={cellId ? "Ask about this location…" : "Select a map cell first…"}
                  disabled={loading}
                  style={{
                    flex: 1, minWidth: 0, boxSizing: "border-box", fontSize: 13, padding: "8px 12px",
                    border: "1px solid var(--col-border)", borderRadius: 10,
                    background: loading ? "var(--col-surface)" : "#fff",
                    color: "var(--col-text)", fontFamily: "var(--font-sans)",
                    outline: "none", transition: "border-color 0.15s, box-shadow 0.15s",
                  }}
                  onFocus={(e) => {
                    e.currentTarget.style.borderColor = "var(--col-crop)";
                    e.currentTarget.style.boxShadow = "0 0 0 3px rgba(45, 154, 95, 0.12)";
                  }}
                  onBlur={(e) => {
                    e.currentTarget.style.borderColor = "var(--col-border)";
                    e.currentTarget.style.boxShadow = "none";
                  }}
                />
                <button
                  id="cropbot-send"
                  onClick={() => sendMessage(input)}
                  disabled={!input.trim() || loading}
                  style={{
                    flexShrink: 0, boxSizing: "border-box", padding: "8px 16px", borderRadius: 10, border: "none",
                    background: input.trim() && !loading ? "var(--col-crop)" : "var(--col-surface-2)",
                    color: input.trim() && !loading ? "#fff" : "var(--col-text-4)",
                    fontSize: 13, fontWeight: 600, fontFamily: "var(--font-sans)",
                    cursor: input.trim() && !loading ? "pointer" : "not-allowed",
                    transition: "background 0.15s, color 0.15s",
                  }}
                  onMouseEnter={(e) => {
                    if (input.trim() && !loading) {
                      (e.currentTarget as HTMLButtonElement).style.background = "var(--col-crop-light)";
                    }
                  }}
                  onMouseLeave={(e) => {
                    (e.currentTarget as HTMLButtonElement).style.background =
                      input.trim() && !loading ? "var(--col-crop)" : "var(--col-surface-2)";
                  }}
                >
                  Send
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>,
    document.body
  );
}
