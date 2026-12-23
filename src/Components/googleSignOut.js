import React from 'react'
import { GoogleLogout } from '@leecheuk/react-google-login'

const client_id = "830332678302-05c3q8bnjjbgmhh4drn86cv2l3e05dmu.apps.googleusercontent.com"

function GoogleSignOut({ className }) {
  return (
    <GoogleLogout
      render={renderProps => (
        <button type="button" className={className} onClick={renderProps.onClick}>Log out</button>
      )}
      clientId={client_id}
      buttonText='signout'
      onLogoutSuccess={() => console.log("Logout Success")}
    />
  )
}

export default GoogleSignOut
