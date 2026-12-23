import React from "react";

const SPECIAL = /[!@#$%^&*()+=\-[\]';,./{}|":<>? ]/;

export const hasSpecialCharacters = (text) => SPECIAL.test(text);

/** A label, its input and the message under it. Pass `children` to use a select. */
export function Field({ id, label, hint, problem, children, ...input }) {
  const note = problem || hint;
  const shared = { id, "aria-invalid": Boolean(problem), "aria-describedby": note ? `${id}-note` : undefined, ...input };
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      {children ? <select {...shared}>{children}</select> : <input {...shared} />}
      {note && (
        <small id={`${id}-note`} className={problem ? "problem" : undefined}>
          {note}
        </small>
      )}
    </div>
  );
}

/** What went wrong, in the backend's own words when it sent any. */
export const reason = (error) => {
  const message = error?.response?.data?.message;
  return typeof message === "string" ? message : "The server didn't answer. Try again in a moment.";
};
