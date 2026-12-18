import { useEffect, useState } from "react";
import {
  CalendarDays,
  ChartNoAxesCombined,
  ChartSpline,
  ChevronDown,
  Download,
  Maximize2,
  Minimize2,
  X,
} from "lucide-react";
import { Flags } from "./Flags";
import { Plot } from "./Plot";
import {
  api,
  query,
  humanDate,
  Instrument,
  pair,
  percent,
  Point,
  price,
  tone,
  Translate,
} from "./market";

const ranges: Record<string, number> = {
  "1W": 7,
  "1M": 30,
  "3M": 90,
  "6M": 180,
  "1Y": 365,
  All: 0,
};
type Props = {
  provider: string;
  item: Instrument;
  items: Instrument[];
  select: (s: string) => void;
  fa: boolean;
  t: Translate;
  revision: string | null;
};

export function Chart({
  provider,
  item,
  items,
  select,
  t,
  fa,
  revision,
}: Props) {
  const [history, setHistory] = useState<{
    symbol: string;
    prices: Point[];
  } | null>(null);
  const [error, setError] = useState(false);
  const [retry, setRetry] = useState(0);
  const [range, setRange] = useState("3M");
  const [period, setPeriod] = useState(["", ""]);
  const [draft, setDraft] = useState<string[] | null>(null);
  const [fill, setFill] = useState(true);
  const [expanded, setExpanded] = useState(false);
  useEffect(() => {
    const cancel = new AbortController();
    setHistory(null);
    setError(false);
    api<{ symbol: string; prices: Point[] }>(
      "instruments/" + item.symbol + "/history/" + query(provider),
      { signal: cancel.signal },
    )
      .then(setHistory)
      .catch(() => {
        if (!cancel.signal.aborted) setError(true);
      });
    return () => cancel.abort();
  }, [provider, item.symbol, revision, retry]);
  useEffect(() => {
    const close = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setDraft(null);
        setExpanded(false);
      }
    };
    document.addEventListener("keydown", close);
    return () => document.removeEventListener("keydown", close);
  }, []);
  const points = history?.symbol === item.symbol ? history.prices : [];
  const end = points.at(-1)?.source_date ?? "";
  const start =
    ranges[range] && end
      ? new Date(Date.parse(end) - ranges[range] * 86400000)
          .toISOString()
          .slice(0, 10)
      : "";
  const data = points.filter((d) =>
    range === "custom"
      ? d.source_date >= period[0] && d.source_date <= period[1]
      : d.source_date >= start,
  );
  const prices = data.map((d) => d.price);
  const last = prices.at(-1);
  const delta = last && prices.length > 1 ? (last / prices[0] - 1) * 100 : null;
  const label =
    range === "custom"
      ? period.join(" — ")
      : range === "All"
        ? t("All", "همه")
        : range;
  const download = () => {
    const fields = [
      "source_date",
      "price",
      "quality",
      "collection__source",
      "collection__retrieved_at",
      "source_timestamp",
      "collection_id",
      "pk",
      "collection__sha256",
    ] as const;
    const csv = [
      "symbol," + fields.join(","),
      ...data.map((row) =>
        [item.symbol, ...fields.map((k) => row[k])].join(","),
      ),
    ].join("\r\n");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    link.download =
      item.symbol +
      "-" +
      data[0].source_date +
      "-" +
      data.at(-1)!.source_date +
      ".csv";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
  const metrics = prices.length
    ? [
        [t("Period high", "بیشترین نرخ"), price(item, Math.max(...prices))],
        [t("Period low", "کمترین نرخ"), price(item, Math.min(...prices))],
        [
          t("Average", "میانگین"),
          price(item, prices.reduce((s, n) => s + n) / prices.length),
        ],
        [t("Observations", "تعداد مشاهدات"), prices.length],
      ]
    : [];

  return (
    <section
      className={"panel chart" + (expanded ? " expanded" : "")}
      id="history"
    >
      <div className="row">
        <label className="pair-select">
          <Flags item={item} />
          <bdi>{pair(item)}</bdi>
          <ChevronDown size={16} />
          <select
            aria-label={t("Select instrument", "انتخاب نماد")}
            value={item.symbol}
            onChange={(e) => select(e.target.value)}
          >
            {items.map((i) => (
              <option key={i.symbol} value={i.symbol}>
                {pair(i)}
              </option>
            ))}
          </select>
        </label>
        <div className="tools">
          <button
            className="icon"
            title={t("Download CSV", "دریافت CSV")}
            disabled={!data.length}
            onClick={download}
          >
            <Download />
          </button>
          <button
            className="icon"
            title={
              expanded ? t("Collapse", "کوچک کردن") : t("Expand", "تمام صفحه")
            }
            onClick={() => setExpanded(!expanded)}
          >
            {expanded ? <Minimize2 /> : <Maximize2 />}
          </button>
        </div>
      </div>
      <div className="readout">
        <strong dir="ltr">{price(item, last)}</strong>
        {delta != null && <bdi className={tone(delta)}>{percent(delta)}</bdi>}
        {data.length > 0 && <span>{label}</span>}
      </div>
      <div className="row rangebar">
        <div className="ranges">
          {Object.keys(ranges).map((key) => (
            <button
              key={key}
              aria-pressed={range === key}
              onClick={() => {
                setRange(key);
                setDraft(null);
              }}
            >
              {key === "All" ? t("All", "همه") : key}
            </button>
          ))}
          <button
            className="icon"
            title={t("Custom dates", "تاریخ دلخواه")}
            aria-pressed={range === "custom"}
            onClick={() =>
              setDraft(
                draft
                  ? null
                  : [
                      data[0]?.source_date || start,
                      data.at(-1)?.source_date || end,
                    ],
              )
            }
          >
            <CalendarDays />
          </button>
        </div>
        <div className="tools style-switch">
          <button
            className="icon"
            title={t("Area chart", "نمودار سطحی")}
            aria-pressed={fill}
            onClick={() => setFill(true)}
          >
            <ChartNoAxesCombined />
          </button>
          <button
            className="icon"
            title={t("Line chart", "نمودار خطی")}
            aria-pressed={!fill}
            onClick={() => setFill(false)}
          >
            <ChartSpline />
          </button>
        </div>
        {draft && (
          <form
            className="dates"
            onSubmit={(e) => {
              e.preventDefault();
              setPeriod(draft);
              setRange("custom");
              setDraft(null);
            }}
          >
            <button
              className="icon"
              type="button"
              aria-label="Close"
              onClick={() => setDraft(null)}
            >
              <X />
            </button>
            {[t("From", "از"), t("To", "تا")].map((s, k) => (
              <label key={k}>
                {s}
                <input
                  required
                  type="date"
                  value={draft[k]}
                  min={k ? draft[0] : undefined}
                  onChange={(e) =>
                    setDraft(
                      k
                        ? [draft[0], e.target.value]
                        : [e.target.value, draft[1]],
                    )
                  }
                />
              </label>
            ))}
            <button className="primary">{t("Apply", "اعمال")}</button>
          </form>
        )}
      </div>
      {error ? (
        <div className="empty" role="alert">
          {t("History unavailable", "تاریخچه در دسترس نیست")}{" "}
          <button onClick={() => setRetry(retry + 1)}>
            {t("Retry", "تلاش دوباره")}
          </button>
        </div>
      ) : !history ? (
        <div className="empty">{t("Loading history…", "دریافت تاریخچه…")}</div>
      ) : !data.length ? (
        <div className="empty">
          {t(
            "No observations in this range.",
            "در این بازه داده‌ای وجود ندارد.",
          )}
        </div>
      ) : (
        <Plot data={data} item={item} fa={fa} fill={fill} />
      )}
      <div className="metrics">
        {metrics.map(([s, v]) => (
          <div key={s}>
            {s}
            <strong dir="ltr">{v}</strong>
          </div>
        ))}
      </div>
      {range === "custom" && !!data.length && (
        <small>
          {humanDate(data[0].source_date, fa)} —{" "}
          {humanDate(data.at(-1)!.source_date, fa)}
        </small>
      )}
    </section>
  );
}
