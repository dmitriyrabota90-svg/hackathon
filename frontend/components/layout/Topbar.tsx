"use client";

import { usePathname } from "next/navigation";

const titles: Array<{ prefix: string; title: string }> = [
  { prefix: "/patients", title: "Пациенты" },
  { prefix: "/upload", title: "Загрузка данных" },
  { prefix: "/uploads", title: "Результат распознавания" },
  { prefix: "/predictions", title: "ML-предложение" },
  { prefix: "/examinations", title: "Заключения" },
  { prefix: "/audit", title: "Аудит действий" },
  { prefix: "/", title: "Рабочий стол" },
];

function getTitle(pathname: string) {
  return titles.find((item) => (item.prefix === "/" ? pathname === "/" : pathname.startsWith(item.prefix)))?.title ?? "Рабочее место";
}

export function Topbar() {
  const pathname = usePathname();
  const title = getTitle(pathname);

  return (
    <header className="sticky top-0 z-30 border-b border-profpat-border bg-profpat-secondary/95 px-4 py-4 backdrop-blur sm:px-6 lg:px-8">
      <div className="mx-auto flex w-full max-w-[1500px] items-center justify-between gap-4">
        <div className="min-w-0">
          <div className="text-xs font-medium uppercase tracking-[0.16em] text-profpat-muted">
            Профосмотр 2026 · ML-контур · Финальное решение принимает врач
          </div>
          <h1 className="mt-1 truncate text-xl font-bold text-profpat-text">{title}</h1>
        </div>
        <div className="flex items-center gap-2">
          <button type="button" className="hidden h-9 w-9 rounded-lg border border-profpat-border bg-profpat-card text-profpat-muted transition hover:border-profpat-blue hover:text-profpat-text sm:inline-flex sm:items-center sm:justify-center" aria-label="Поиск">
            ⌕
          </button>
          <button type="button" className="hidden h-9 w-9 rounded-lg border border-profpat-border bg-profpat-card text-profpat-muted transition hover:border-profpat-blue hover:text-profpat-text sm:inline-flex sm:items-center sm:justify-center" aria-label="Уведомления">
            •
          </button>
          <div className="rounded-lg border border-profpat-orange/30 bg-profpat-orange/10 px-3 py-2 text-xs font-semibold text-profpat-orange">
            Финальное решение принимает врач
          </div>
        </div>
      </div>
    </header>
  );
}
