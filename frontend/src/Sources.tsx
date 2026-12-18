import { useEffect, useState } from "react";
import { api, query, stamp, Translate } from "./market";

type Attempt = {
  pk: number;
  started: string;
  status: string;
  trigger: string;
  batch__inserted: number | null;
};
type Comparison = {
  date?: string;
  h10: string;
  ecb: string;
  percent_of_h10: string;
  absolute: string;
};
type Health = {
  background: string;
  results: { id: string; health: string; error: string }[];
};
type Quality = {
  symbol: string;
  status: string;
  flags: number;
  revisions: number;
};

export function Sources({
  code,
  symbol,
  fa,
  t,
  revision,
  details,
}: {
  code: string;
  symbol: string;
  fa: boolean;
  t: Translate;
  revision: string | null;
  details: boolean;
}) {
  const [data, setData] = useState<{
    health: Health;
    attempts: Attempt[];
    comparison: Comparison;
    quality: Quality[];
  }>();
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let active = true;
    const update = () =>
      Promise.all([
        api<Health>("v1/providers/"),
        api<{ results: Attempt[] }>("v1/collections/" + query(code)),
        api<Comparison>(
          "v1/instruments/" + encodeURIComponent(symbol) + "/comparison/",
        ),
        api<{ results: Quality[] }>("v1/data-quality/" + query(code)),
      ])
        .then(([health, history, comparison, quality]) => {
          if (active) {
            setData({
              health,
              attempts: history.results,
              comparison,
              quality: quality.results,
            });
            setFailed(false);
          }
        })
        .catch(() => {
          if (active) setFailed(true);
        });
    void update();
    const interval = setInterval(update, 60000);
    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [code, symbol, revision]);
  if (failed)
    return (
      <p role="alert">{t("Monitoring unavailable", "وضعیت در دسترس نیست")}</p>
    );
  if (!data) return null;
  const { health, attempts, comparison: c, quality } = data;
  const source = health.results.find((s) => s.id === code);
  const q = quality.find((r) => r.symbol === symbol);
  const labels: Record<string, string> = {
    ok: "سالم",
    inactive: "غیرفعال",
    unavailable: "در دسترس نیست",
    active: "فعال",
    unverified: "تأیید نشده",
    no_recent_pulse: "بدون پیام اخیر",
    validated: "معتبر",
    suspicious: "نیازمند بررسی",
    stale: "قدیمی",
    missing: "فاقد داده",
    success: "موفق",
    failed: "ناموفق",
    temporary: "خطای موقت",
    running: "در حال اجرا",
    scheduled: "زمان‌بندی",
    manual: "دستی",
    cli: "خط فرمان",
  };
  const label = (s: string) => (fa ? (labels[s] ?? s) : s.replaceAll("_", " "));
  return (
    <section className="monitor panel">
      <div className="monitor-line">
        <span>
          {t("Provider", "منبع")} ·{" "}
          <strong>{label(source?.health ?? "unverified")}</strong>{" "}
          {source?.error}
        </span>
        <span>
          <bdi>{symbol}</bdi> · {label(q?.status ?? "unverified")}
        </span>
        <span>
          {t("Flagged rows", "ردیف‌های علامت‌دار")} · {q?.flags ?? "—"}
        </span>
        <span>
          {t("Background jobs", "پردازش پس‌زمینه")} · {label(health.background)}
        </span>
      </div>
      {c.date && (
        <div className="compare">
          <h2>
            {t("EUR/USD reference comparison", "مقایسهٔ نرخ مرجع یورو به دلار")}{" "}
            · <bdi>{c.date}</bdi>
          </h2>
          <div className="monitor-line" dir="ltr">
            <b>H.10 {Number(c.h10).toFixed(6)}</b>
            <b>ECB {Number(c.ecb).toFixed(6)}</b>
            <b>
              Δ {Number(c.absolute).toFixed(6)} ·{" "}
              {Number(c.percent_of_h10).toFixed(3)}%{" "}
              {t("of H.10", "نسبت به H.10")}
            </b>
          </div>
          <small>
            {t(
              "Latest shared date. Methods differ and exact observation times are unknown. This gap is descriptive only.",
              "آخرین تاریخ مشترک است. روش‌ها متفاوت‌اند و ساعت دقیق مشاهده مشخص نیست. اختلاف صرفاً توصیفی است.",
            )}
          </small>
        </div>
      )}
      {details && (
        <div className="compare">
          <h2>{t("Recent attempts", "تلاش‌های اخیر")}</h2>
          {!attempts.length && (
            <p>{t("No attempts recorded", "تلاشی ثبت نشده است")}</p>
          )}
          {attempts.map((a) => (
            <div key={a.pk} className="monitor-line">
              <bdi>{stamp(a.started, fa)}</bdi>
              <span>
                {label(a.trigger)} · {label(a.status)}
              </span>
              <span>
                {t("Inserted", "درج‌شده")} {a.batch__inserted ?? "—"}
              </span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
