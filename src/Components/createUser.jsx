import React, { useState, useEffect } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import NavBar from "./navBar";
import { Person } from "./person";
import { Field, reason } from "./field";
import "../styling/createAndUpdateUser.css";

function CreateUser() {
  const navigate = useNavigate();

  const [accounts, setAccounts] = useState({});
  const [fullname, setFullname] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [problems, setProblems] = useState({});
  const [error, setError] = useState("");

  useEffect(() => {
    axios
      .get("/allusers")
      .then((res) => setAccounts(res.data[0])) // the accounts, keyed by id
      .catch((err) => {
        // Only logged in users can read the list. The server also refuses an email that is taken.
        if (err.response?.status !== 401) setError(reason(err));
      });
  }, []);

  const handleFormSubmit = async (event) => {
    event.preventDefault();
    const user = { fullname: fullname.trim(), email: email.trim(), password: password.trim() };
    const taken = Object.values(accounts).some((account) => account.email?.toLowerCase() === user.email.toLowerCase());
    const found = {
      fullname: !user.fullname && "Enter the full name.",
      email: !event.currentTarget.email.validity.valid || !user.email ? "Enter a valid email." : taken && "This email already has an account.",
      password: !user.password && "Set a password.",
    };
    setProblems(found);
    if (Object.values(found).some(Boolean)) return;
    try {
      await axios.post("/create_user", user);
      navigate("/adduserdata");
    } catch (err) {
      setError(reason(err));
    }
  };

  return (
    <>
      <NavBar />
      <div className="split formPage">
        <main>
          <h1>Add a user</h1>
          <p className="intro">Start with the account. Username, age and city come next.</p>
          {error && <p className="formError" role="alert">{error}</p>}
          <form noValidate onSubmit={handleFormSubmit}>
            <Field id="fullname" label="Full name" maxLength="20" autoComplete="off" value={fullname}
              problem={problems.fullname} onChange={(e) => setFullname(e.target.value)} />
            <Field id="email" label="Email" type="email" maxLength="24" autoComplete="off" value={email}
              problem={problems.email} onChange={(e) => setEmail(e.target.value)} />
            <div className="full">
              <Field id="password" label="Password" type="password" maxLength="20" autoComplete="new-password" value={password}
                hint="Up to 20 characters." problem={problems.password} onChange={(e) => setPassword(e.target.value)} />
            </div>
            <div className="full">
              <button className="button">Continue</button>
            </div>
          </form>
        </main>
        <Person name={fullname.trim()} facts={[["Email", email.trim()]]} />
      </div>
    </>
  );
}

export default CreateUser;
