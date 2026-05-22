"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const navGroups = [
  {
    title: "Основное",
    items: [
      { href: "/", label: "Дашборд", icon: "⌂" },
      { href: "/patients", label: "Пациенты", icon: "●", badge: "12" },
      { href: "/examinations", label: "Заключения", icon: "▤" },
      { href: "/examinations", label: "Карта филиалов", icon: "◇" },
    ],
  },
  {
    title: "Анализ",
    items: [
      { href: "/patients/1001", label: "Лаборатория", icon: "◆" },
      { href: "/patients/1001", label: "Функциональные", icon: "♥" },
      { href: "/patients", label: "Противопоказания", icon: "!", badge: "3" },
      { href: "/examinations", label: "Статистика", icon: "◔" },
    ],
  },
  {
    title: "Система",
    items: [
      { href: "/", label: "Настройки", icon: "⚙" },
      { href: "/audit", label: "Аудит", icon: "◈" },
      { href: "/", label: "Помощь", icon: "?" },
    ],
  },
];

function isActive(pathname: string, href: string) {
  if (href === "/") return pathname === "/";
  return pathname === href || pathname.startsWith(`${href}/`);
}

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed inset-y-0 left-0 z-40 hidden w-[260px] flex-col border-r border-profpat-border bg-profpat-secondary md:flex">
      <div className="border-b border-profpat-border px-5 py-5">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-profpat-blue to-blue-700 text-lg font-black text-white shadow-lg shadow-profpat-blue/20">
            AI
          </div>
          <div>
            <div className="text-base font-bold tracking-tight text-profpat-text">ПрофПат AI</div>
            <div className="text-xs text-profpat-muted">v2.1 · Приказ 29н</div>
          </div>
        </div>
      </div>

      <nav className="flex-1 space-y-6 overflow-y-auto px-3 py-5">
        {navGroups.map((group) => (
          <div key={group.title}>
            <div className="mb-2 px-3 text-[10px] font-bold uppercase tracking-[0.18em] text-profpat-muted">{group.title}</div>
            <div className="space-y-1">
              {group.items.map((item) => {
                const active = isActive(pathname, item.href);
                return (
                  <Link
                    key={`${group.title}-${item.label}`}
                    href={item.href}
                    className={`flex items-center gap-3 rounded-lg border px-3 py-2.5 text-sm font-medium transition ${
                      active
                        ? "border-profpat-blue/30 bg-profpat-blue/10 text-profpat-blue"
                        : "border-transparent text-profpat-muted hover:border-profpat-border hover:bg-profpat-card hover:text-profpat-text"
                    }`}
                  >
                    <span className="flex h-6 w-6 items-center justify-center rounded-md bg-profpat-card text-xs">{item.icon}</span>
                    <span className="min-w-0 flex-1 truncate">{item.label}</span>
                    {item.badge && <span className="rounded-full bg-profpat-red px-2 py-0.5 text-[10px] font-bold text-white">{item.badge}</span>}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-profpat-border p-4">
        <div className="rounded-xl border border-profpat-blue/20 bg-profpat-blue/10 p-3">
          <div className="text-xs font-semibold text-profpat-blue">Контур поддержки решения</div>
          <p className="mt-1 text-xs leading-5 text-profpat-muted">
            ML предлагает риск и факторы. Финальное заключение принимает профпатолог.
          </p>
        </div>
      </div>
    </aside>
  );
}
