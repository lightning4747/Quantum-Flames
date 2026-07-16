import { useState } from "react";
import type { FlamesResponse } from "./api/flames";
import { fetchFlames } from "./api/flames";
import { LoadingSpinner } from "./components/LoadingSpinner";
import { NameForm } from "./components/NameForm";
import { ResultCard } from "./components/ResultCard";
import "./App.css";

type AppState = "idle" | "loading" | "result" | "error";

export default function App() {
  const [state, setState] = useState<AppState>("idle");
  const [result, setResult] = useState<FlamesResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (name1: string, name2: string) => {
    setState("loading");
    setError(null);
    try {
      const data = await fetchFlames(name1, name2);
      setResult(data);
      setState("result");
    } catch (err: unknown) {
      const msg =
        typeof err === "object" && err !== null && "message" in err
          ? String((err as { message: unknown }).message)
          : "Something went wrong. Please try again.";
      setError(msg);
      setState("error");
    }
  };

  const reset = () => {
    setState("idle");
    setResult(null);
    setError(null);
  };

  return (
    <div className="app">
      <div className="bg-stars" aria-hidden="true" />
      <div className="bg-glow" aria-hidden="true" />

      <main className="card">
        <header className="app-header">
          <div className="logo-mark">⚛</div>
          <h1 className="app-title">Quantum FLAMES</h1>
          <p className="app-sub">fate, measured through superposition</p>
        </header>

        {state === "idle" && (
          <NameForm onSubmit={handleSubmit} />
        )}

        {state === "loading" && (
          <LoadingSpinner />
        )}

        {state === "result" && result && (
          <section className="result-section">
            <ResultCard {...result} />
            <button className="reset-btn" onClick={reset} id="try-again-btn">
              ↩ Try Again
            </button>
          </section>
        )}

        {state === "error" && (
          <section className="error-section">
            <div className="error-icon">⚠</div>
            <p className="error-msg">{error}</p>
            <button className="reset-btn" onClick={reset} id="retry-btn">
              ↩ Try Again
            </button>
          </section>
        )}
      </main>
    </div>
  );
}
