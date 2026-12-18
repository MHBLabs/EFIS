import { useEffect, useRef, useState } from "react";
import { humanDate, Instrument, Point, price } from "./market";

export function Spark({ values, id }: { values: number[]; id: string }) {
  const min = Math.min(...values);
  const span = Math.max(...values) - min || 1;
  const path = values
    .map(
      (p, i) =>
        (i ? "L" : "M") +
        (i * 112) / (values.length - 1) +
        " " +
        (37 - (34 * (p - min)) / span),
    )
    .join(" ");
  return (
    <svg
      className="spark"
      viewBox="0 0 112 46"
      preserveAspectRatio="none"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={id} x2="0" y2="1">
          <stop stopColor="currentColor" stopOpacity=".23" />
          <stop offset="1" stopColor="currentColor" stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={path + " V46 H0 Z"} fill={"url(#" + id + ")"} />
      <path
        d={path}
        fill="none"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinejoin="round"
        vectorEffect="non-scaling-stroke"
      />
    </svg>
  );
}

type PlotProps = {
  data: Point[];
  item: Instrument;
  fa: boolean;
  fill: boolean;
};
export function Plot({ data, item, fa, fill }: PlotProps) {
  const box = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ width: 700, height: 300 });
  const [index, setIndex] = useState<number | null>(null);
  useEffect(() => {
    const observer = new ResizeObserver(([e]) => setSize(e.contentRect));
    observer.observe(box.current!);
    return () => observer.disconnect();
  }, []);
  const { width, height } = size;
  const w = Math.max(100, width - 72),
    h = Math.max(80, height - 54);
  const prices = data.map((d) => d.price);
  const times = data.map((d) => Date.parse(d.source_date));
  const last = prices.length - 1;
  const high = Math.max(...prices),
    low = Math.min(...prices);
  const span = high - low || high * 0.01;
  const min = low - span * 0.1;
  const x = (i: number) =>
    last
      ? 5 + ((w - 10) * (times[i] - times[0])) / (times[last] - times[0])
      : w / 2;
  const y = (v: number) => 12 + h * (1 - (v - min) / (span * 1.2));
  const path = prices
    .map((p, i) => (i ? "L" : "M") + x(i) + " " + y(p))
    .join(" ");
  const count = Math.min(data.length, width < 500 ? 3 : 6);
  const active = index == null ? null : Math.min(index, last);
  const marker = active ?? last;
  const labelY = y(prices[marker]);
  const ticks = Array.from({ length: 6 }, (_, i) => min + (span * 1.2 * i) / 5);

  return (
    <div
      dir="ltr"
      className="plot"
      ref={box}
      tabIndex={0}
      role="slider"
      aria-label={fa ? "نرخ تاریخی" : "Historical rate"}
      aria-valuemin={0}
      aria-valuemax={last}
      aria-valuenow={marker}
      aria-valuetext={
        data[marker].source_date + " " + price(item, prices[marker])
      }
      onKeyDown={(e) => {
        if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
          e.preventDefault();
          setIndex(
            Math.max(
              0,
              Math.min(last, marker + (e.key === "ArrowLeft" ? -1 : 1)),
            ),
          );
        }
        if (e.key === "Escape") setIndex(null);
      }}
      onBlur={() => setIndex(null)}
      onPointerLeave={() => setIndex(null)}
      onPointerMove={(e) => {
        const px = e.clientX - e.currentTarget.getBoundingClientRect().left;
        let nearest = 0;
        for (let i = 1; i <= last; i++)
          if (Math.abs(x(i) - px) < Math.abs(x(nearest) - px)) nearest = i;
        setIndex(nearest);
      }}
    >
      <svg width="100%" height="100%">
        <defs>
          <linearGradient id="area" x2="0" y2="1">
            <stop stopColor="var(--plot)" stopOpacity=".29" />
            <stop offset=".99" stopColor="var(--plot)" stopOpacity=".005" />
          </linearGradient>
        </defs>
        {ticks.map((v) => (
          <g key={v}>
            <line
              x2={w}
              y1={y(v)}
              y2={y(v)}
              stroke="var(--line)"
              strokeDasharray="4 4"
            />
            {Math.abs(y(v) - labelY) > 18 && (
              <text x={width - 5} y={y(v) + 4} textAnchor="end">
                {price(item, v)}
              </text>
            )}
          </g>
        ))}
        {Array.from({ length: count }, (_, k) => {
          const i = count === 1 ? 0 : Math.round((last * k) / (count - 1));
          return (
            <text
              key={i}
              x={x(i)}
              y={height - 7}
              textAnchor={
                k === 0 ? "start" : k === count - 1 ? "end" : "middle"
              }
            >
              {humanDate(
                data[i].source_date,
                fa,
                times[last] - times[0] > 31536000000,
              )}
            </text>
          );
        })}
        {fill && (
          <path
            d={path + " V" + (h + 13) + " H" + x(0) + " Z"}
            fill="url(#area)"
          />
        )}
        <path
          d={path}
          stroke="var(--plot)"
          strokeWidth="2.3"
          strokeLinejoin="round"
          strokeLinecap="round"
          fill="none"
        />
        <line
          x2={w}
          y1={labelY}
          y2={labelY}
          stroke="var(--plot)"
          opacity=".55"
          strokeDasharray="4 4"
        />
        <rect
          x={w + 3}
          y={labelY - 12}
          width="68"
          height="24"
          rx="5"
          fill="var(--plot)"
        />
        <text
          className="axisValue"
          x={w + 37}
          y={labelY + 4}
          textAnchor="middle"
        >
          {price(item, prices[marker])}
        </text>
        {active != null && (
          <line
            x1={x(active)}
            x2={x(active)}
            y1="8"
            y2={h + 12}
            stroke="var(--muted)"
            strokeDasharray="4 4"
          />
        )}
        <circle
          cx={x(marker)}
          cy={labelY}
          r="9"
          fill="var(--plot)"
          opacity=".18"
        />
        <circle
          cx={x(marker)}
          cy={labelY}
          r="4.5"
          fill="var(--plot)"
          stroke="var(--panel)"
          strokeWidth="1.5"
        />
      </svg>
      {active != null && (
        <div
          className="tooltip"
          style={{
            left: Math.max(0, Math.min(x(marker) - 70, width - 154)),
            top: labelY < 90 ? labelY + 18 : labelY - 83,
          }}
        >
          {humanDate(data[marker].source_date, fa)}
          <b>
            {price(item, prices[marker])} {item.quote_currency}
          </b>
        </div>
      )}
    </div>
  );
}
