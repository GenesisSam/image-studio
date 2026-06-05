"use client";
import { useRef } from "react";

export interface ReferenceImageInputProps {
  value: File[];
  onChange: (files: File[]) => void;
  strength: number;
  onStrengthChange: (v: number) => void;
  disabled?: boolean;
}

const MAX_REFS = 3;

export function ReferenceImageInput({
  value,
  onChange,
  strength,
  onStrengthChange,
  disabled,
}: ReferenceImageInputProps) {
  const inputRef = useRef<HTMLInputElement>(null);

  function handleFiles(list: FileList | null) {
    if (!list) return;
    const next = [...value, ...Array.from(list)].slice(0, MAX_REFS);
    onChange(next);
  }
  function removeAt(i: number) {
    onChange(value.filter((_, idx) => idx !== i));
  }

  return (
    <div className="reference-input">
      <label className="control-label">레퍼런스 이미지 · 최대 {MAX_REFS}장</label>
      <div className="reference-thumbs">
        {value.map((f, i) => (
          <div key={i} className="reference-thumb">
            <img alt={f.name} src={URL.createObjectURL(f)} />
            <button type="button" aria-label="remove" onClick={() => removeAt(i)}>
              ×
            </button>
          </div>
        ))}
        {value.length < MAX_REFS && (
          <button
            type="button"
            className="reference-add"
            disabled={disabled}
            onClick={() => inputRef.current?.click()}
          >
            +
          </button>
        )}
      </div>
      <input
        ref={inputRef}
        data-testid="ref-file-input"
        type="file"
        accept="image/png,image/jpeg"
        multiple
        hidden
        onChange={(e) => handleFiles(e.target.files)}
      />
      {value.length > 0 && (
        <div className="reference-strength">
          <label className="control-label">
            레퍼런스 반영 강도: {strength.toFixed(2)}
          </label>
          <input
            type="range"
            min={0}
            max={1}
            step={0.01}
            value={strength}
            onChange={(e) => onStrengthChange(Number(e.target.value))}
          />
        </div>
      )}
    </div>
  );
}
