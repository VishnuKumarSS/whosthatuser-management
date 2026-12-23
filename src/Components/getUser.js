import React, { useEffect, useRef, useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import NavBar from "./navBar";
import { Lettering } from "./brand";
import Notice from "./notice";
import { Face, Pattern, Person } from "./person";
import { reason } from "./field";
import "../styling/getUser.css";

/** The backend sends accounts and details apart, both keyed by id. This joins them. */
const join = ([accounts, details]) =>
  Object.keys(accounts).map((id) => ({ id, ...accounts[id], ...details[id] }));

/** The update page reads the chosen user from here. */
const remember = (user) => {
  localStorage.setItem("LocalStorageUserName", user.username);
  localStorage.setItem("LocalStorageUserAge", user.userage);
  localStorage.setItem("LocalStorageUserCity", user.usercity);
  localStorage.setItem("LocalStorageUserType", user.usertype);
  localStorage.setItem("LocalStorageEmail", user.email);
  localStorage.setItem("LocalStorageFullName", user.fullname);
};

export default function GetUser() {
  const navigate = useNavigate();
  const dialog = useRef(null);

  const [me, setMe] = useState(undefined); // undefined while loading, null when nobody is logged in
  const [users, setUsers] = useState([]);
  const [search, setSearch] = useState("");
  const [pickedId, setPickedId] = useState(null);
  const [failed, setFailed] = useState(false);
  const [toast, setToast] = useState("");

  const load = () =>
    axios
      .get("/allusers")
      .then((res) => setUsers(join(res.data)))
      .catch(() => setFailed(true));

  useEffect(() => {
    axios
      .get("/current_user")
      .then((res) => setMe(res.data[1] || { usertype: "normal" }))
      .catch(() => setMe(null));
    load();
  }, []);

  useEffect(() => {
    if (!toast) return undefined;
    const timer = setTimeout(() => setToast(""), 4000);
    return () => clearTimeout(timer);
  }, [toast]);

  if (me === undefined) return <NavBar />;

  if (!me || failed) {
    return (
      <>
        <NavBar />
        <Notice
          title={me ? "Can’t reach the server" : "You’re not logged in"}
          text={me ? "The list of users didn't load. Check that the backend is running, then try again." : "Log in to see the users."}
        >
          {me ? (
            <button className="button" onClick={() => window.location.reload()}>Try again</button>
          ) : (
            <Link className="button" to="/login">Log in</Link>
          )}
        </Notice>
      </>
    );
  }

  const canEdit = me.usertype === "admin" || me.usertype === "superuser";
  const wanted = search.trim().toLowerCase();
  const shown = users
    .filter((user) => !wanted || (user.username || "").toLowerCase().includes(wanted))
    .sort((a, b) => (b.username?.toLowerCase() === wanted) - (a.username?.toLowerCase() === wanted));
  const picked = shown.find((user) => user.id === pickedId) || shown[0];

  const onDelete = async () => {
    dialog.current.close();
    try {
      await axios.delete(`/${picked.username}`);
      setToast(`${picked.username} was deleted`);
      setPickedId(null);
      load();
    } catch (error) {
      setToast(reason(error));
    }
  };

  return (
    <>
      <NavBar />
      <div className="split listPage">
        <main>
          <div className="listHead">
            <h1>Users <span>{shown.length}</span></h1>
            <input
              className="search"
              type="search"
              aria-label="Search by username"
              placeholder="Search by username"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          {shown.length > 0 ? (
            <table className="users">
              <thead>
                <tr>
                  <th>User</th>
                  <th className="wide">City</th>
                  <th className="wide">Age</th>
                  <th>Type</th>
                </tr>
              </thead>
              <tbody>
                {shown.map((user) => (
                  <tr key={user.id} className={user !== picked ? undefined : user.id === pickedId ? "picked open" : "picked"} onClick={() => setPickedId(user.id)}>
                    <td>
                      <button type="button" className="who" aria-pressed={user === picked}>
                        <Pattern name={user.username || user.fullname} size={36} />
                        <span>
                          <b>{user.fullname}</b>
                          <small>{user.username || "No details yet"}</small>
                        </span>
                      </button>
                    </td>
                    <td className="wide">{user.usercity}</td>
                    <td className="wide number">{user.userage}</td>
                    <td>{user.usertype}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="nobody">{wanted ? `No username matches "${search.trim()}".` : "No users yet."}</p>
          )}
        </main>

        {picked ? (
          <Person
            name={picked.fullname}
            handle={picked.username}
            open={picked.id === pickedId}
            facts={[["Email", picked.email], ["City", picked.usercity], ["Age", picked.userage], ["Type", picked.usertype], ["ID", picked.id]]}
          >
            <button type="button" className="button plain close" onClick={() => setPickedId(null)}>Close</button>
            {canEdit && picked.username && (
              <div className="actions">
                <button type="button" className="button mint" onClick={() => { remember(picked); navigate("/update"); }}>Update</button>
                <button
                  type="button"
                  className="button coral"
                  disabled={picked.username === me.username}
                  title={picked.username === me.username ? "You can't delete yourself" : undefined}
                  onClick={() => dialog.current.showModal()}
                >
                  Delete
                </button>
              </div>
            )}
          </Person>
        ) : (
          <aside className="person"><Face size={96} /></aside>
        )}
      </div>

      <dialog ref={dialog} className="confirm" aria-labelledby="confirm-title">
        <h2 id="confirm-title"><Lettering>{`Delete ${picked?.username}?`}</Lettering></h2>
        <p>Their account and details are removed. This can't be undone.</p>
        <div>
          <button type="button" className="button plain" onClick={() => dialog.current.close()}>Cancel</button>
          <button type="button" className="button coral" onClick={onDelete}>Delete user</button>
        </div>
      </dialog>

      {toast && <p className="toast" role="status">{toast}</p>}
    </>
  );
}
