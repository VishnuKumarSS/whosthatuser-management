import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import axios from "axios";
import { Brand, Lettering } from "./brand";
import Wall from "./wall";
import { Field, reason } from "./field";
import "../styling/createAndUpdateUser.css";
import "../styling/home.css";

function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const loginUser = async (event) => {
    event.preventDefault();
    try {
      await axios.post("/login", { email, password });
      navigate("/");
    } catch (err) {
      setError(reason(err));
    }
  };

  return (
    <div className="front">
      <main>
        <Brand />
        <div className="loginUser">
          <h1><Lettering>Log in</Lettering></h1>
          <form onSubmit={loginUser}>
            {error && <p className="formError" role="alert">{error}</p>}
            <Field id="email" label="Email" type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            <Field id="password" label="Password" type="password" required autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} />
            <button className="button">Log in</button>
            <p>New here? <Link to="/adduser">Register</Link></p>
          </form>
        </div>
      </main>
      <Wall />
    </div>
  );
}

export default Login;
