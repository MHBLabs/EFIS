import us from "flag-icons/flags/1x1/us.svg";
import eu from "flag-icons/flags/1x1/eu.svg";
import jp from "flag-icons/flags/1x1/jp.svg";
import gb from "flag-icons/flags/1x1/gb.svg";
import ca from "flag-icons/flags/1x1/ca.svg";
import au from "flag-icons/flags/1x1/au.svg";
import ch from "flag-icons/flags/1x1/ch.svg";
import nz from "flag-icons/flags/1x1/nz.svg";
import cn from "flag-icons/flags/1x1/cn.svg";
import india from "flag-icons/flags/1x1/in.svg";
import mx from "flag-icons/flags/1x1/mx.svg";
import { Instrument } from "./market";

const flags: Record<string, string> = {
  USD: us,
  EUR: eu,
  JPY: jp,
  GBP: gb,
  CAD: ca,
  AUD: au,
  CHF: ch,
  NZD: nz,
  CNY: cn,
  INR: india,
  MXN: mx,
};

export function Flags({ item }: { item: Instrument }) {
  const [a, b] = [flags[item.base_currency], flags[item.quote_currency]];
  return a && b ? (
    <span className="flags" aria-hidden="true">
      <img src={a} alt="" />
      <img src={b} alt="" />
    </span>
  ) : null;
}
