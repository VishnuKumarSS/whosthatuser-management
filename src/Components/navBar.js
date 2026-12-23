import React, { useState, useEffect } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import axios from "axios";
import { Brand } from "./brand";
import GoogleSignOut from "./googleSignOut";

const isAdmin = (user) => user?.usertype === "admin" || user?.usertype === "superuser";

function NavBar() {
  const [loggedIn, setLoggedIn] = useState(false);
  const [user, setUser] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    axios
      .get("/current_user")
      .then((res) => {
        setUser(res.data[1] || null); // no second part means the user hasn't added their details yet
        setLoggedIn(true);
      })
      .catch(() => setLoggedIn(false));
  }, []);

  const logoutUser = async () => {
    try {
      await axios.post("/logout");
      navigate("/");
    } catch (error) {
      if (error.response?.status) alert(error.response.data.message);
    }
  };

  return (
    <header className="bar">
      <Brand />
      {loggedIn && <NavLink to="/allusers">Users</NavLink>}
      {loggedIn && isAdmin(user) && <NavLink to="/adduser">Add user</NavLink>}
      {loggedIn && !user && <NavLink to="/adduserdata">Add your details</NavLink>}
      {loggedIn && <span onClick={logoutUser}><GoogleSignOut /></span>}
    </header>
  );
}

export default NavBar;
