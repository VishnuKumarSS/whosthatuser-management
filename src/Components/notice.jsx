import React from "react";
import { Lettering } from "./brand";
import { Face } from "./person";

/** A framed message that takes the whole page. Pass the button as `children`. */
export default function Notice({ title, text, children }) {
  return (
    <main className="notice">
      <div className="frame">
        <div>
          <Face size={72} />
          <h1><Lettering>{title}</Lettering></h1>
          <p>{text}</p>
          {children}
        </div>
      </div>
    </main>
  );
}
