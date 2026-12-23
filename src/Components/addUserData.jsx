import React, { useState, useEffect } from "react";
import axios from "axios";
import { Link } from "react-router-dom";
import NavBar from "./navBar";
import { Person } from "./person";
import { Field, hasSpecialCharacters, reason } from "./field";
import "../styling/createAndUpdateUser.css";

function AddUserData() {
  const [details, setDetails] = useState({});
  const [canPickAdmin, setCanPickAdmin] = useState(false);
  const [username, setUsername] = useState("");
  const [userage, setUserage] = useState("");
  const [usercity, setUsercity] = useState("");
  const [usertype, setUsertype] = useState("normal");
  const [problems, setProblems] = useState({});
  const [created, setCreated] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    axios
      .get("/current_user")
      .then((res) => setCanPickAdmin(["admin", "superuser"].includes(res.data[1]?.usertype)))
      .catch(() => {});
    axios
      .get("/allusers")
      .then((res) => setDetails(res.data[1])) // the details, keyed by id
      .catch((err) => setError(reason(err)));
  }, []);

  const handleFormSubmit = async (event) => {
    event.preventDefault();
    const user = { username: username.trim(), userage, usercity: usercity.trim(), usertype };
    const taken = Object.values(details).some((other) => other.username?.toLowerCase() === user.username.toLowerCase());
    const found = {
      username: !user.username
        ? "Enter a username."
        : hasSpecialCharacters(user.username)
          ? "Leave out spaces and special characters."
          : taken && "This username is taken.",
      userage: !userage && "Enter the age.",
      usercity: !user.usercity && "Enter the city.",
    };
    setProblems(found);
    if (Object.values(found).some(Boolean)) return;
    try {
      await axios.post("/add_user_data", user);
      setCreated(true);
    } catch (err) {
      setError(reason(err));
    }
  };

  return (
    <>
      <NavBar />
      <div className="split formPage">
        <main>
          {created ? (
            <>
              <h1>{`${username.trim()} is added`}</h1>
              <p className="intro">The account and details are saved.</p>
              <div><Link className="button" to="/">Back to home</Link></div>
            </>
          ) : (
            <>
              <h1>Add the details</h1>
              <p className="intro">These show up in the list of users.</p>
              {error && <p className="formError" role="alert">{error}</p>}
              <form noValidate onSubmit={handleFormSubmit}>
                <Field id="username" label="Username" maxLength="20" autoComplete="off" value={username}
                  hint="No spaces or special characters." problem={problems.username} onChange={(e) => setUsername(e.target.value)} />
                <Field id="usercity" label="City" maxLength="20" value={usercity}
                  problem={problems.usercity} onChange={(e) => setUsercity(e.target.value)} />
                <Field id="userage" label="Age" type="number" min="0" value={userage}
                  problem={problems.userage} onChange={(e) => setUserage(e.target.value.slice(0, 3))} />
                <Field id="usertype" label="Type" value={usertype} onChange={(e) => setUsertype(e.target.value)}>
                  <option value="normal">Normal</option>
                  {canPickAdmin && <option value="admin">Admin</option>}
                </Field>
                <div className="full">
                  <button className="button">Save user</button>
                </div>
              </form>
            </>
          )}
        </main>
        <Person handle={username.trim()} facts={[["City", usercity.trim()], ["Age", userage], ["Type", usertype]]} />
      </div>
    </>
  );
}

export default AddUserData;
