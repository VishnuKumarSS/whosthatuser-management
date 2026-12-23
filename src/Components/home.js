import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import axios from "axios";
import { Brand, Lettering } from "./brand";
import GoogleSignOut from "./googleSignOut";
import GoogleSignIn from "./googleSignIn";
import Wall from "./wall";
import "../styling/home.css";

export default function Home() {
  const [user, setUser] = useState(null);
  const [loggedIn, setLoggedIn] = useState(false);

  const logoutUser = async () => {
    await axios.post("/logout");
    setUser(null);
    setLoggedIn(false);
  };

  useEffect(() => {
    axios
      .get("/current_user")
      .then((res) => {
        setUser(res.data[1] || { usertype: "normal" }); // users without details count as "normal"
        setLoggedIn(true);
      })
      .catch(() => setLoggedIn(false));
  }, []);

  return (
    <div className="front">
      <main>
        <Brand />
        <div>
          <h1 aria-label="Who's that user?"><Lettering>Who’s that user?</Lettering></h1>
          <p className="lead">Look anyone up, fix their details, or add someone new.</p>
          <nav>
            {loggedIn ? (
              <>
                <Link className="button" to="/allusers">See all users</Link>
                {user.usertype !== "normal" && <Link className="button second" to="/adduser">Add a user</Link>}
                <span onClick={logoutUser}><GoogleSignOut className="button second" /></span>
              </>
            ) : (
              <>
                <Link className="button" to="/login">Log in</Link>
                <Link className="button second" to="/adduser">Register</Link>
                <GoogleSignIn />
              </>
            )}
          </nav>
        </div>
      </main>
      <Wall />
    </div>
  );
}
