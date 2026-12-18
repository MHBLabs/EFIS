export type Point = {
  source_date: string;
  price: number;
  quality: string;
  collection__source?: string;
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
  s ? humanDate(s, fa) + " · " + s.slice(11, 16) + " UTC" : "—";

export async function api<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch("/api/" + url, options);
  if (!response.ok) throw new Error(String(response.status));
  return response.json();
}
export async function sync() {
  const token = document.cookie
    .split("; ")
    .find((x) => x.startsWith("csrftoken="))
    ?.split("=")[1];
  return api<{ inserted: number }>("refresh/", {
    method: "POST",
    headers: { "X-CSRFToken": token ?? "" },
  });
}
