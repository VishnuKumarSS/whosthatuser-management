import React from "react";
import { Lettering } from "./brand";

const SQUARES = 5;
/** A question mark, for a user without a name yet. */
const UNKNOWN = [[1, 0], [2, 0], [3, 0], [3, 1], [2, 2], [3, 2], [2, 4]];
/** Ink, purple, pink, green, amber and blue: about as strong as the brand purple, far apart in hue. */
const COLOURS = ["#1f1f23", "oklch(0.58 0.16 290)", "oklch(0.64 0.145 355)", "oklch(0.59 0.095 165)", "oklch(0.63 0.12 55)", "oklch(0.61 0.105 238)"];

/** Turns a name into a steady stream of numbers, so a user always gets the same pattern. */
function numbers(text) {
  let seed = 2166136261;
  for (const letter of text) seed = Math.imul(seed ^ letter.charCodeAt(0), 16777619);
  return () => {
    seed = Math.imul(seed ^ (seed >>> 15), 2246822519) + 0x6d2b79f5;
    seed ^= seed >>> 13;
    return seed >>> 0;
  };
}

/** A mirrored pattern of squares drawn from the user's name. */
export function Pattern({ name, size }) {
  const next = numbers(name || "");
  const colour = name ? COLOURS[(next() >>> 16) % COLOURS.length] : "oklch(0.66 0.13 290)";
  const cells = name ? [] : UNKNOWN;
  for (let y = 0; name && y < SQUARES; y++) {
    for (let x = 0; x < Math.ceil(SQUARES / 2); x++) {
      if (next() % 100 > 54) continue;
      cells.push([x, y]);
      if (x !== SQUARES - 1 - x) cells.push([SQUARES - 1 - x, y]);
    }
  }
  return (
    <svg className="pattern" width={size} height={size} viewBox="-1 -1 7 7" shapeRendering="crispEdges" aria-hidden="true">
      <rect x="-1" y="-1" width="7" height="7" fill="#fff" />
      <path fill={colour} d={cells.map(([x, y]) => `M${x} ${y}h1v1h-1z`).join("")} />
    </svg>
  );
}

/** A pattern in an outlined tile with a hatched edge. Without a name it shows a question mark. */
export function Face({ name, size }) {
  return <div className="face"><Pattern name={name} size={size} /></div>;
}

/** The panel beside the list and the forms: who this user is. */
export function Person({ name, handle, facts, open, children }) {
  return (
    <aside className={open ? "person open" : "person"} aria-live="polite">
      <Face name={handle || name} size={96} />
      <h2><Lettering>{name || handle || "New user"}</Lettering></h2>
      {name && handle && <p className="handle">{handle}</p>}
      <dl>
        {facts
          .filter(([, value]) => value)
          .map(([label, value]) => (
            <React.Fragment key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </React.Fragment>
          ))}
      </dl>
      {children}
    </aside>
  );
}
