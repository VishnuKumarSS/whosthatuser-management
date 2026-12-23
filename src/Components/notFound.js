import React from "react";
import { Link } from "react-router-dom";
import { Brand } from "./brand";
import Notice from "./notice";

function NotFound() {
  return (
    <>
      <header className="bar"><Brand /></header>
      <Notice title="There’s no page here" text="The link may be old, or the address has a typo.">
        <Link className="button" to="/">Back to home</Link>
      </Notice>
    </>
  );
}

export default NotFound;
