import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowDownRight,
  ArrowUpRight,
  Clock3,
  Database,
  ExternalLink,
  Globe2,
  LayoutGrid,
  ListTree,
  Moon,
  RefreshCw,
  Search,
  Star,
  Sun,
  X,
} from "lucide-react";
import "@fontsource-variable/inter";
import "@fontsource-variable/vazirmatn";
import "./styles.css";
import mark from "./mark.svg";
import { Sources } from "./Sources";
import { Chart } from "./Chart";
import { Flags } from "./Flags";
import { Spark } from "./Plot";
import {
  api,
  query,
  humanDate,
  Instrument,
  pair,
  percent,
  price,
  stamp,
  Summary,
  sync,
  tone,
  Translate,
} from "./market";

function Cards({
  items,
  select,
  t,
}: {
  items: Instrument[];
  select: (s: string) => void;
  t: Translate;
}) {
  return (
    <div className="cards">
      {items.slice(0, 4).map((i) => {
        const change =
          i.spark.length > 1 ? (i.spark.at(-1)! / i.spark[0] - 1) * 100 : null;
        return (
          <button
            className="panel card"
            key={i.symbol}
            onClick={() => select(i.symbol)}
            title={
              t(
                "Change across last 30 observations",
                "تغییر در ۳۰ مشاهدهٔ اخیر",
              ) +
              " · " +
              (i.latest?.source_date ?? "—")
            }
          >
            <span className="card-title">
              <Flags item={i} />
              <bdi>{pair(i)}</bdi>
            </span>
            <strong dir="ltr">{price(i, i.latest?.price)}</strong>
            {change != null && (
              <div className={tone(change) + " card-bottom"}>
                {change !== 0 &&
                  (change > 0 ? (
                    <ArrowUpRight size={16} />
                  ) : (
                    <ArrowDownRight size={16} />
                  ))}
                <bdi>{percent(change)}</bdi>
                <small>
                  {t(i.spark.length + " obs.", i.spark.length + " مشاهده")}
                </small>
                <Spark values={i.spark} id={"spark" + i.symbol} />
              </div>
            )}
          </button>
        );
      })}
    </div>
  );
}

type ListProps = {
  items: Instrument[];
  current: string;
  select: (s: string) => void;
  t: Translate;
  full: boolean;
  fa: boolean;
};
function InstrumentList({ items, current, select, t, full, fa }: ListProps) {
  const [query, setQuery] = useState("");
  const [onlyStars, setOnlyStars] = useState(false);
  const [stars, setStars] = useState<string[]>(() =>
    JSON.parse(localStorage.efisStars || "[]"),
  );
  const [search, setSearch] = useState(false);
  const filtered = items.filter(
    (i) =>
      (!onlyStars || stars.includes(i.symbol)) &&
      (i.symbol + " " + i.name)
        .toLowerCase()
        .includes(query.trim().toLowerCase().replace("/", "")),
  );
  return (
    <section className={"panel instruments" + (full ? " full" : "")}>
      <div className="row list-title">
        {search ? (
          <input
            autoFocus
            aria-label={t("Search pairs", "جست‌وجوی نماد")}
            placeholder={t("Search pairs…", "جست‌وجوی نماد…")}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        ) : (
          <h2>
            {full
              ? t("All instruments", "همهٔ نمادها")
              : t("Instruments", "نمادها")}{" "}
            <small>{filtered.length}</small>
          </h2>
        )}
        <div className="tools">
          <button
            className="icon"
            title={t("Search", "جست‌وجو")}
            onClick={() => {
              setSearch(!search);
              setQuery("");
            }}
          >
            {search ? <X /> : <Search />}
          </button>
          <button
            className="icon"
            title={t("Favorites only", "فقط برگزیده‌ها")}
            aria-pressed={onlyStars}
            onClick={() => setOnlyStars(!onlyStars)}
          >
            <Star fill={onlyStars ? "currentColor" : "none"} />
          </button>
        </div>
      </div>
      <div className="columns">
        <span>{t("Pair", "نماد")}</span>
        {full && (
          <>
            <span>{t("Unit", "واحد")}</span>
            <span>{t("Observation", "تاریخ مشاهده")}</span>
            <span>{t("Quality", "کیفیت")}</span>
          </>
        )}
        <span>{t("Rate", "نرخ")}</span>
        <span title={t("Since previous observation", "نسبت به مشاهدهٔ قبلی")}>
          {t("Daily Δ", "تغییر روزانه")}
        </span>
      </div>
      <div className="rows">
        {filtered.map((i) => {
          const starred = stars.includes(i.symbol);
          return (
            <div
              key={i.symbol}
              className={
                "instrument-row" + (current === i.symbol ? " selected" : "")
              }
            >
              <button className="instrument" onClick={() => select(i.symbol)}>
                <span className="id">
                  <Flags item={i} />
                  <bdi>{pair(i)}</bdi>
                </span>
                {full && (
                  <>
                    <bdi>{i.unit}</bdi>
                    <span>
                      {i.latest ? humanDate(i.latest.source_date, fa) : "—"}
                    </span>
                    <span>
                      {i.latest
                        ? i.latest.quality === "suspicious"
                          ? t("Review", "نیازمند بررسی")
                          : t("Validated", "معتبر")
                        : i.supported
                          ? t("No data", "بدون داده")
                          : t("Unmapped", "بدون منبع")}
                    </span>
                  </>
                )}
                <bdi>{price(i, i.latest?.price)}</bdi>
                {i.change == null ? (
                  <span>—</span>
                ) : (
                  <bdi className={tone(i.change)}>{percent(i.change)}</bdi>
                )}
              </button>
              <button
                className="star icon"
                aria-label={t("Favorite ", "برگزیده ") + i.symbol}
                aria-pressed={starred}
                onClick={() => {
                  const next = starred
                    ? stars.filter((s) => s !== i.symbol)
                    : [...stars, i.symbol];
                  setStars(next);
                  localStorage.efisStars = JSON.stringify(next);
                }}
              >
                <Star fill={starred ? "currentColor" : "none"} />
              </button>
            </div>
          );
        })}
        {!filtered.length && (
          <div className="empty">
            {t("No matching instruments", "نمادی یافت نشد")}
          </div>
        )}
      </div>
    </section>
  );
}

function App() {
  const [fa, setFa] = useState(localStorage.efisLang === "fa");
  const [light, setLight] = useState(localStorage.efisTheme === "light");
  const [page, setPage] = useState(0);
  const [symbol, setSymbol] = useState("USDJPY");
  const [summary, setSummary] = useState<Summary>();
  const [busy, setBusy] = useState(true);
  const [message, setMessage] = useState("");
  const t: Translate = (en, per) => (fa ? per : en);
  const titles = [
    t("Overview", "نمای کلی"),
    t("Instruments", "نمادها"),
    t("Data sources", "منابع داده"),
  ];
  const items = summary?.instruments ?? [];
  const item = items.find((i) => i.symbol === symbol) ?? items[0];
  const source = summary?.source;
  const code = source?.id ?? "h10";
  const latest = item?.latest;
  const age = item?.age_days;
  useEffect(() => {
    document.documentElement.lang = localStorage.efisLang = fa ? "fa" : "en";
    document.documentElement.dir = fa ? "rtl" : "ltr";
    document.documentElement.dataset.theme = localStorage.efisTheme = light
      ? "light"
      : "dark";
  }, [fa, light]);
  async function load(refresh = false, target = code) {
    setBusy(true);
    setMessage("");
    try {
      const result = refresh ? await sync(target) : null;
      setSummary(await api<Summary>("overview/" + query(target)));
      if (target !== code)
        setSymbol(target === "paprika" ? "BTCUSD" : "EURUSD");
      if (result) setMessage(result.inserted ? "new" : "same");
    } catch (error) {
      setMessage(
        error instanceof Error && error.message === "429"
          ? "wait"
          : refresh
            ? "failed"
            : "offline",
      );
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    void load();
  }, []);
  const select = (s: string) => {
    setSymbol(s);
    setPage(0);
    if (window.innerWidth <= 900)
      requestAnimationFrame(() =>
        document
          .querySelector("#history")
          ?.scrollIntoView({ behavior: "smooth" }),
      );
  };
  const status: Record<string, string> = {
    new: t("New observations saved.", "داده‌های جدید ذخیره شدند."),
    same: t(
      "Source checked. No new observations.",
      "منبع بررسی شد. دادهٔ جدیدی وجود ندارد.",
    ),
    wait: t(
      "Please wait 10 seconds between refreshes.",
      "بین درخواست‌ها ۱۰ ثانیه صبر کنید.",
    ),
    failed: t(
      "Refresh failed. Existing data was preserved.",
      "دریافت ناموفق بود. داده‌های قبلی حفظ شدند.",
    ),
    offline: t(
      "Cannot load market data. Check the API connection.",
      "اتصال به سرویس داده برقرار نشد.",
    ),
  };
  const list = item && (
    <InstrumentList
      items={items}
      t={t}
      current={item.symbol}
      select={select}
      full={page === 1}
      fa={fa}
    />
  );
  const sourceDate = latest ? humanDate(latest.source_date, fa) : "—";
  const dates = new Set(
    items.flatMap((i) => (i.latest ? [i.latest.source_date] : [])),
  );
  const observation =
    dates.size === 1
      ? humanDate([...dates][0], fa)
      : dates.size > 1
        ? t("Mixed dates", "تاریخ‌های متفاوت")
        : null;
  return (
    <>
      <header>
        <div className="shell bar">
          <button className="logo" onClick={() => setPage(0)}>
            <img alt="" src={mark} />
            EFIS
          </button>
          <nav>
            {[LayoutGrid, ListTree, Database].map((Icon, n) => (
              <button
                key={n}
                aria-current={page === n ? "page" : undefined}
                onClick={() => setPage(n)}
              >
                <Icon />
                {titles[n]}
              </button>
            ))}
          </nav>
          <div className="utilities">
            <span className={"connection" + (!summary ? " pending" : "")}>
              <i />
              {summary
                ? t("API connected", "متصل به API")
                : busy
                  ? t("Connecting", "در حال اتصال")
                  : t("Offline", "قطع اتصال")}
            </span>
            <button
              className="language"
              onClick={() => setFa(!fa)}
              aria-label={fa ? "English" : "فارسی"}
            >
              <Globe2 />
              {fa ? "EN" : "فارسی"}
            </button>
            <button
              className="icon"
              title={
                light
                  ? t("Dark theme", "حالت تیره")
                  : t("Light theme", "حالت روشن")
              }
              onClick={() => setLight(!light)}
            >
              {light ? <Moon /> : <Sun />}
            </button>
          </div>
        </div>
      </header>
      <main className="shell">
        <div className="row heading">
          <div>
            <h1>
              {page === 0
                ? t("Market overview", "نمای کلی بازار")
                : titles[page]}
            </h1>
            <p>
              {code === "paprika"
                ? t(
                    "Daily USD aggregates · delayed",
                    "قیمت تجمیعی روزانه به دلار · با تأخیر",
                  )
                : t("Daily FX reference rates", "نرخ‌های مرجع روزانهٔ ارز")}
              {observation && (
                <>
                  <span className="dot" /> <bdi>{observation}</bdi>
                </>
              )}
            </p>
          </div>
          <div className="actions">
            <div className="updated">
              <Clock3 />
              {t("Last sync", "آخرین دریافت")}{" "}
              <bdi>{stamp(source?.retrieved_at ?? null, fa)}</bdi>
            </div>
            <button
              className="primary"
              disabled={busy}
              onClick={() => load(!!summary)}
            >
              <RefreshCw className={busy ? "spin" : ""} />
              {busy ? t("Loading…", "دریافت…") : t("Refresh", "به‌روزرسانی")}
            </button>
          </div>
        </div>
        <div
          className="sources"
          role="group"
          aria-label={t("Market and provider", "بازار و منبع")}
        >
          {[
            ["h10", t("Forex · H.10", "ارز · H.10")],
            ["ecb", t("Forex · ECB", "ارز · ECB")],
            ["paprika", t("Crypto · CoinPaprika", "رمزارز · CoinPaprika")],
          ].map(([id, name]) => (
            <button
              key={id}
              disabled={busy}
              aria-pressed={id === code}
              onClick={() => void load(false, id)}
            >
              {name}
            </button>
          ))}
        </div>
        {message && (
          <div className="notice" role="status">
            {status[message]}
            <button
              className="icon"
              title={t("Dismiss", "بستن")}
              onClick={() => setMessage("")}
            >
              <X />
            </button>
          </div>
        )}
        {!summary && busy && (
          <div className="empty panel">
            {t("Loading instruments…", "در حال دریافت نمادها…")}
          </div>
        )}
        {summary && !items.length && (
          <div className="empty panel">
            {t(
              "No active instruments. Check Django admin.",
              "هیچ نمادی فعال نیست. پنل مدیریت را بررسی کنید.",
            )}
          </div>
        )}
        {page === 0 && item && (
          <>
            <Cards items={items} select={select} t={t} />
            <div className="workspace">
              <Chart
                key={code}
                provider={code}
                item={item}
                items={items}
                select={select}
                t={t}
                fa={fa}
                revision={source?.retrieved_at ?? null}
              />
              {list}
            </div>
            <div className="source-strip">
              <div className="mobile-sync">
                <Clock3 />
                {t("Last sync", "آخرین دریافت")}{" "}
                <bdi>{stamp(source?.retrieved_at ?? null, fa)}</bdi>
              </div>
              <button onClick={() => setPage(2)}>
                <Database />
                {t("Source", "منبع")}{" "}
                <bdi>{item.supported ? source?.name : "—"}</bdi>
                <ExternalLink />
              </button>
              <div>
                {t("Latest rate", "آخرین نرخ")} <bdi>{sourceDate}</bdi>
              </div>
              <div
                className={
                  "fresh" + (age != null && age <= 1 ? " current" : "")
                }
              >
                <i />
                {age == null
                  ? t("No data", "بدون داده")
                  : age === 0
                    ? t("Today", "امروز")
                    : t(age + "d old", age + " روز قبل")}
              </div>
            </div>
          </>
        )}
        {page === 1 && list}
        {page === 2 && source && (
          <section className="panel details">
            <h2>
              <Database />
              {source.name}
            </h2>
            <p>
              {code === "ecb"
                ? t(
                    "European Central Bank · 90-day direct EUR/USD reference rates. Non-executable.",
                    "بانک مرکزی اروپا · نرخ مرجع مستقیم یورو به دلار برای ۹۰ روز اخیر، غیرمعاملاتی.",
                  )
                : code === "paprika"
                  ? t(
                      "CoinPaprika USD aggregates for completed UTC dates. Personal use only.",
                      "قیمت تجمیعی دلاری CoinPaprika برای روزهای کامل UTC، فقط برای استفادهٔ شخصی.",
                    )
                  : t(
                      "Federal Reserve Board via FRED and the datasets/exchange-rates archive. Daily spot reference observations, published with a delay. No executable bids or asks.",
                      "نرخ مرجع روزانهٔ بازار نقدی از فدرال رزرو از طریق FRED و آرشیو عمومی با تأخیر انتشار. نرخ خرید و فروش معاملاتی در دسترس نیست.",
                    )}
            </p>
            {code === "h10" && (
              <p>
                {t(
                  "The archive uses local currency per USD. EFIS inverts EUR, GBP, AUD and NZD pairs. Blank rows are skipped. Cards compare 30 observations. The list compares the latest two.",
                  "واحد منبع ارز محلی به ازای یک دلار است. نرخ یورو، پوند و دلار استرالیا و نیوزیلند معکوس می‌شود. مقادیر خالی حذف می‌شوند. کارت‌ها ۳۰ مشاهده و فهرست دو مشاهدهٔ آخر را مقایسه می‌کنند.",
                )}
              </p>
            )}
            <dl>
              {[
                [
                  t("Source observation", "زمان مشاهدهٔ منبع"),
                  latest?.source_timestamp
                    ? stamp(latest.source_timestamp, fa)
                    : sourceDate,
                ],
                [
                  t("Publication", "انتشار"),
                  code === "h10"
                    ? t("Weekly archive · delayed", "آرشیو هفتگی · با تأخیر")
                    : code === "ecb"
                      ? t(
                          "Working days · around 16:00 CET",
                          "روزهای کاری · حدود ۱۶ به وقت اروپای مرکزی",
                        )
                      : t(
                          "Completed UTC dates · delay unknown",
                          "روزهای کامل UTC · تأخیر نامشخص",
                        ),
                ],
                [
                  t("Integration", "وضعیت اتصال"),
                  source.retrieved_at
                    ? t("Stored observations", "مشاهدات ذخیره‌شده")
                    : t("Awaiting first refresh", "منتظر اولین دریافت"),
                ],
                [
                  t("Last successful retrieval", "آخرین دریافت موفق"),
                  stamp(source.retrieved_at, fa),
                ],
                [
                  t("Active mapped instruments", "نمادهای فعال متصل"),
                  items.filter((i) => i.supported).length,
                ],
                [
                  t("Missing values skipped", "مقادیر خالی کنارگذاشته‌شده"),
                  source.missing ?? "—",
                ],
                ["SHA-256", source.sha256 ?? "—"],
              ].map(([k, v]) => (
                <div key={k}>
                  <dt>{k}</dt>
                  <dd>
                    <bdi>{v}</bdi>
                  </dd>
                </div>
              ))}
            </dl>
            <a href={source.url} target="_blank" rel="noreferrer">
              {t("Source", "منبع")} <ExternalLink />
            </a>
          </section>
        )}
        {item && source && page !== 1 && (
          <Sources
            key={code + item.symbol}
            code={code}
            symbol={item.symbol}
            fa={fa}
            t={t}
            revision={source.retrieved_at}
            details={page === 2}
          />
        )}
      </main>
    </>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
