import React, { useState, useEffect } from "react";
import axios from "axios";
import { Link } from "react-router-dom";
import NavBar from "./navBar";
import { Lettering } from "./brand";
import Notice from "./notice";
import { Person } from "./person";
import { Field, hasSpecialCharacters, reason } from "./field";
import "../styling/createAndUpdateUser.css";

/** The user picked on the list page. */
const saved = (key) => localStorage.getItem(`LocalStorage${key}`) || "";

function UpdateUser() {
  const [me, setMe] = useState(undefined); // undefined while loading, null when nobody is logged in
  const [everyone, setEveryone] = useState([{}, {}]);
  const [before] = useState({ username: saved("UserName"), email: saved("Email") });
  const [user, setUser] = useState({
    username: before.username,
    userage: saved("UserAge"),
    usercity: saved("UserCity"),
    usertype: saved("UserType") || "normal",
    email: before.email,
    fullname: saved("FullName"),
  });
  const [problems, setProblems] = useState({});
  const [updated, setUpdated] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    axios
      .get("/current_user")
      .then((res) => setMe(res.data[1] || { usertype: "normal" }))
      .catch(() => setMe(null));
    axios
      .get("/allusers")
      .then((res) => setEveryone(res.data))
      .catch((err) => setError(reason(err)));
  }, []);

  const change = (key) => (event) => {
    const { value } = event.target;
    setUser((old) => ({ ...old, [key]: key === "userage" ? value.slice(0, 3) : value }));
  };

  const handleFormSubmit = async (event) => {
    event.preventDefault();
    const [accounts, details] = everyone;
    const next = { ...user, username: user.username.trim(), usercity: user.usercity.trim(), email: user.email.trim(), fullname: user.fullname.trim() };
    const usedBy = (list, key) =>
      next[key].toLowerCase() !== before[key].toLowerCase() &&
      Object.values(list).some((other) => other[key]?.toLowerCase() === next[key].toLowerCase());
    const found = {
      fullname: !next.fullname && "Enter the full name.",
      email: !event.currentTarget.email.validity.valid || !next.email ? "Enter a valid email." : usedBy(accounts, "email") && "This email already has an account.",
      username: !next.username
        ? "Enter a username."
        : hasSpecialCharacters(next.username)
          ? "Leave out spaces and special characters."
          : usedBy(details, "username") && "This username is taken.",
      userage: !next.userage && "Enter the age.",
      usercity: !next.usercity && "Enter the city.",
    };
    setProblems(found);
    if (Object.values(found).some(Boolean)) return;
    try {
      await axios.put(`/${before.username}`, next);
      setUpdated(true);
    } catch (err) {
      setError(reason(err));
    }
  };

  if (me === undefined) return <NavBar />;

  if (!me || (me.usertype !== "admin" && me.usertype !== "superuser")) {
    return (
      <>
        <NavBar />
        <Notice
          title={me ? "Only admins can update users" : "You’re not logged in"}
          text={me ? "Ask an admin to make the change for you." : "Log in as an admin to update a user."}
        >
          <Link className="button" to={me ? "/allusers" : "/login"}>{me ? "Back to users" : "Log in"}</Link>
        </Notice>
      </>
    );
  }

  return (
    <>
      <NavBar />
      <div className="split formPage">
        <main>
          {updated ? (
            <>
              <h1><Lettering>{`${user.username.trim()} is updated`}</Lettering></h1>
              <p className="intro">The new details are saved.</p>
              <div><Link className="button" to="/allusers">Back to users</Link></div>
            </>
          ) : (
            <>
              <h1><Lettering>{`Update ${before.username || "user"}`}</Lettering></h1>
              <p className="intro">Change what you need, then save.</p>
              {error && <p className="formError" role="alert">{error}</p>}
              <form noValidate onSubmit={handleFormSubmit}>
                <Field id="fullname" label="Full name" maxLength="20" value={user.fullname} problem={problems.fullname} onChange={change("fullname")} />
                <Field id="email" label="Email" type="email" maxLength="24" value={user.email} problem={problems.email} onChange={change("email")} />
                <Field id="username" label="Username" maxLength="20" value={user.username} hint="No spaces or special characters." problem={problems.username} onChange={change("username")} />
                <Field id="usercity" label="City" maxLength="20" value={user.usercity} problem={problems.usercity} onChange={change("usercity")} />
                <Field id="userage" label="Age" type="number" min="0" value={user.userage} problem={problems.userage} onChange={change("userage")} />
                <Field id="usertype" label="Type" value={user.usertype} onChange={change("usertype")}>
                  <option value="normal">Normal</option>
                  <option value="admin">Admin</option>
                </Field>
                <div className="full">
                  <button className="button">Save changes</button>
                </div>
              </form>
            </>
          )}
        </main>
        <Person name={user.fullname.trim()} handle={user.username.trim()}
          facts={[["Email", user.email.trim()], ["City", user.usercity.trim()], ["Age", user.userage], ["Type", user.usertype]]} />
      </div>
    </>
  );
}

export default UpdateUser;
