import React from "react";
import { Link } from "react-router-dom";

/** The logo tile. The icon is "user-round-search" from Lucide (ISC licence). */
function Tile() {
  return (
    <span className="tile">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <circle cx="10" cy="8" r="5" />
        <path d="M2 21a8 8 0 0 1 10.434-7.62" />
        <circle cx="18" cy="18" r="3" />
        <path d="m22 22-1.9-1.9" />
      </svg>
    </span>
  );
}

/** The logo and name, linked to the home page. */
export function Brand() {
  return (
    <Link className="brand" to="/" aria-label="WhosThatUser">
      <Tile />
      <span className="name">WhosThatUser</span>
    </Link>
  );
}
