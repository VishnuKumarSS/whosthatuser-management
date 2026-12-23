import React from "react";
import { Link } from "react-router-dom";
import { Brand } from "./brand";
import GoogleSignIn from "./googleSignIn";
import Wall from "./wall";
import "../styling/home.css";

function GooglePage() {
  return (
    <div className="front">
      <main>
        <Brand />
        <div>
          <h1>Log in</h1>
          <p className="lead">Use your Google account, or <Link to="/login">log in with your email</Link>.</p>
          <nav><GoogleSignIn className="button" /></nav>
        </div>
      </main>
      <Wall />
    </div>
  );
}

export default GooglePage;
