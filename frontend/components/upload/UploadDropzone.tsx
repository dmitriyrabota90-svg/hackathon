"use client";

import { useRef, useState } from "react";

export function UploadDropzone({ onFile, fileName }: { onFile: (file: File) => void; fileName?: string }) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragging, setDragging] = useState(false);

  return (
    <div
      className={`app-card border-2 border-dashed p-10 text-center transition ${
        dragging ? "border-profpat-blue bg-profpat-blue/10" : "border-profpat-border hover:border-profpat-blue/60"
      }`}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        const file = event.dataTransfer.files[0];
        if (file) onFile(file);
      }}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".csv,.pdf"
        className="hidden"
        onChange={(event) => {
          const file = event.target.files?.[0];
          if (file) onFile(file);
        }}
      />
      <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl border border-profpat-blue/30 bg-profpat-blue/10 text-3xl text-profpat-blue">↑</div>
      <div className="mt-5 text-xl font-bold text-profpat-text">Перетащите PDF или CSV сюда</div>
      <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-profpat-muted">
        Файл будет сохранён, распознан и проверен на полноту признаков перед запуском ML-модели.
      </p>
      {fileName && <div className="mx-auto mt-4 w-fit rounded-lg border border-profpat-green/30 bg-profpat-green/10 px-3 py-2 text-sm font-medium text-profpat-green">{fileName}</div>}
      <button type="button" onClick={() => inputRef.current?.click()} className="app-button-secondary mt-6">
        Выбрать файл
      </button>
    </div>
  );
}
