export type Point = {
  source_date: string;
  price: number;
  quality: string;
  source_timestamp?: string | null;
  collection__source?: string;
  collection_id?: number;
  pk?: number;
  collection__sha256?: string;
  collection__retrieved_at: string;
};
export type Instrument = {
  name: string;
  symbol: string;
  unit: string;
  contract: string;
  asset_class: string;
  market: string;
  quote_currency: string;
  base_currency: string;
  supported: boolean;
  age_days: number | null;
  latest: Point | null;
  change: number | null;
  spark: number[];
};
export type Summary = {
  instruments: Instrument[];
  source: {
    id: string;
    name: string;
    url: string;
    retrieved_at: string | null;
    sha256: string | null;
    missing: number | null;
  };
};
export type Translate = (en: string, fa: string) => string;

export function pair(i: Instrument) {
  return i.asset_class === "fx" &&
    i.base_currency + i.quote_currency === i.symbol
    ? i.base_currency + "/" + i.quote_currency
    : i.symbol;
}

export function price(i: Instrument, p?: number) {
  return p == null ? "—" : p.toFixed(i.quote_currency === "JPY" ? 3 : 4);
}
export const percent = (v: number) => (v > 0 ? "+" : "") + v.toFixed(2) + "%";
export const tone = (v: number) => (v > 0 ? "up" : v < 0 ? "down" : "flat");
export const humanDate = (s: string, fa: boolean, year = true) =>
  new Date(s).toLocaleDateString(fa ? "fa-IR-u-ca-gregory" : "en-US", {
    timeZone: "UTC",
    month: "short",
    day: "numeric",
    year: year ? "numeric" : undefined,
  });
export const stamp = (s: string | null, fa: boolean) =>
  s
    ? new Date(s).toLocaleString(fa ? "fa-IR-u-ca-gregory" : "en-GB", {
        timeZone: "Asia/Tehran",
        dateStyle: "medium",
        timeStyle: "short",
      }) + (fa ? " تهران" : " Tehran")
    : "—";

export async function api<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch("/api/" + url, options);
  if (!response.ok) throw new Error(String(response.status));
  return response.json();
}
export const query = (code: string) =>
  code === "h10" ? "" : "?provider=" + encodeURIComponent(code);
export async function sync(code: string) {
  const token = document.cookie
    .split("; ")
    .find((x) => x.startsWith("csrftoken="))
    ?.split("=")[1];
  return api<{ inserted: number }>("refresh/" + query(code), {
    method: "POST",
    headers: { "X-CSRFToken": token ?? "" },
  });
}
