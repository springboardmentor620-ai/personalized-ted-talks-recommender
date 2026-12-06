export function authError(error) {
    const messages = {
        "auth/invalid-credential": "Email or password is incorrect.",
        "auth/wrong-password": "Email or password is incorrect.",
        "auth/user-not-found": "Email or password is incorrect.",
        "auth/invalid-email": "Enter a valid email address.",
        "auth/email-already-in-use": "This email is already registered. Try signing in.",
        "auth/weak-password": "Choose a stronger password.",
        "auth/too-many-requests": "Too many attempts. Try again later.",
        "auth/network-request-failed": "Network connection failed. Please try again.",
        "auth/popup-closed-by-user": "Google sign-in was cancelled.",
        "auth/popup-blocked": "Allow popups in your browser to sign in with Google.",
        "auth/unauthorized-domain": "This website is not authorized in Firebase Authentication.",
        "auth/operation-not-allowed": "This sign-in method is not enabled in Firebase.",
        "auth/user-disabled": "This account is disabled."
    };
    return messages[error?.code] || "Unable to complete the request. Please try again.";
}
