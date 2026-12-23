import React from "react";
import { Pattern } from "./person";

/** A wall of user patterns, for the home and login pages. */
export default function Wall() {
  return (
    <div className="wall" aria-hidden="true">
      {Array.from({ length: 48 }, (_, i) => (
        <Pattern key={i} name={`user${i * 7 + 3}`} size={120} />
      ))}
    </div>
  );
}
