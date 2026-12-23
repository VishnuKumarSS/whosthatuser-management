import React, {useState} from 'react'
import { GoogleLogin } from '@leecheuk/react-google-login'
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const client_id = "830332678302-05c3q8bnjjbgmhh4drn86cv2l3e05dmu.apps.googleusercontent.com"

function GoogleSignIn({ className = "button second" }) {
  
  const [ created, setCreated ] = useState(false);
  let navigate = useNavigate();

  const handleOnSuccess = async (res) => {
    console.log("Login Success! Current Google User Data : ", res)
    try{
      let name= res.profileObj.name
      let email= res.profileObj.email
      let googleId= res.profileObj.googleId
      await axios
            .post("/google_signin", {
        name,
        email,
        googleId
      })
      // .then(()=>
      // navigate("/adduserdata")
      // )

      // query if the user exist or not
      axios
        .get("/current_user")
        .then((res) => {
          console.log('home',res);
          if (res.data[1] === undefined) {
            navigate("/adduserdata")
                }
                else{
            console.log('User datas are already provided.')
            navigate("/allusers")
          }
        })
        .catch((err) => {
          console.log("error:", err);
        })
      // setLoggedIn(true)
      setCreated(true);

      // setLoggedIn(true)
      console.log('User Logged IN'); // we are awaiting to get the response.
      // if this works properly then it will navigate it to the given route.
    }
      catch(error){
      console.log(error)
      if (error.response.status === 401) {
        alert(error.response.data.message);
      }
    };
  };
  // return fetch('http://localhost:5000/google_signin', {
  //   'method': 'POST',
  //   headers : {'Content-Type' : 'application/json'},
  //   body: JSON.stringify(res.profileObj)
  // },
  // console.log('without JSON stringify : ', res.profileObj),
  // console.log('JSON stringify data : ',JSON.stringify(res.profileObj))
  // )
  // .catch(error => console.log('Error in handlingOnSuccess :', error))
  // }

  const handleOnFailure = (res) => {
    console.log("Login Failed! Current User: ", res)
  }
  if (created) return null

  return (
    <GoogleLogin
      render={renderProps => (
        <button type="button" className={className} onClick={renderProps.onClick}>
          <img src="google-icon.png" alt="" style={{ height: "16px" }} />
          Log in with Google
        </button>
      )}
      clientId={client_id}
      buttonText='signin'
      onSuccess={handleOnSuccess}
      onFailure={handleOnFailure}
      cookiePolicy={'single_host_origin'}
      isSignedIn={true}
    />
  )
}

export default GoogleSignIn;
