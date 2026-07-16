import { useState } from "react";
import "./NameForm.css";

interface Props {
  onSubmit: (name1: string, name2: string) => void;
  disabled?: boolean;
}

const NAME_RE = /^[a-zA-Z ]+$/;

function validateName(value: string): string | null {
  const trimmed = value.trim();
  if (!trimmed) return "Name is required.";
  if (trimmed.length > 50) return "Max 50 characters.";
  if (!NAME_RE.test(trimmed)) return "Letters and spaces only.";
  return null;
}

export function NameForm({ onSubmit, disabled = false }: Props) {
  const [name1, setName1] = useState("");
  const [name2, setName2] = useState("");
  const [err1, setErr1] = useState<string | null>(null);
  const [err2, setErr2] = useState<string | null>(null);
  const [touched1, setTouched1] = useState(false);
  const [touched2, setTouched2] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const e1 = validateName(name1);
    const e2 = validateName(name2);
    setErr1(e1);
    setErr2(e2);
    setTouched1(true);
    setTouched2(true);
    if (!e1 && !e2) {
      onSubmit(name1.trim(), name2.trim());
    }
  };

  return (
    <form className="name-form" onSubmit={handleSubmit} noValidate>
      <h2 className="form-title">Who are you?</h2>

      <div className="field-group">
        <div className={`field ${touched1 && err1 ? "field--error" : ""}`}>
          <label htmlFor="name1">Name 1</label>
          <input
            id="name1"
            type="text"
            value={name1}
            placeholder="Enter first name"
            autoComplete="off"
            disabled={disabled}
            onChange={(e) => {
              setName1(e.target.value);
              if (touched1) setErr1(validateName(e.target.value));
            }}
            onBlur={() => {
              setTouched1(true);
              setErr1(validateName(name1));
            }}
          />
          {touched1 && err1 && <span className="field-error">{err1}</span>}
        </div>

        <div className="field-divider">✦</div>

        <div className={`field ${touched2 && err2 ? "field--error" : ""}`}>
          <label htmlFor="name2">Name 2</label>
          <input
            id="name2"
            type="text"
            value={name2}
            placeholder="Enter second name"
            autoComplete="off"
            disabled={disabled}
            onChange={(e) => {
              setName2(e.target.value);
              if (touched2) setErr2(validateName(e.target.value));
            }}
            onBlur={() => {
              setTouched2(true);
              setErr2(validateName(name2));
            }}
          />
          {touched2 && err2 && <span className="field-error">{err2}</span>}
        </div>
      </div>

      <button
        type="submit"
        className="submit-btn"
        disabled={disabled}
        id="find-fate-btn"
      >
        <span className="btn-glow" />
        Find Our Fate
      </button>
    </form>
  );
}
