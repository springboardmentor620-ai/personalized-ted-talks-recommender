import { useState } from "react";
import {
signInWithEmailAndPassword,
signInWithPopup,
sendPasswordResetEmail
} from "firebase/auth";

import { auth, googleProvider } from "../firebase";

import "./Login.css";

function Login({ onSwitchToSignup }) {


const [email, setEmail] = useState("");
const [password, setPassword] = useState("");
const [error, setError] = useState("");
const [loading, setLoading] = useState(false);

const handleEmailLogin = async (e) => {

e.preventDefault();

setError("");
setLoading(true);

try {

  await signInWithEmailAndPassword(
    auth,
    email,
    password
  );

} catch (error) {

  setError(error.message);

} finally {

  setLoading(false);

}

};

const handleGoogleLogin = async () => {

setError("");

try {

  await signInWithPopup(auth, googleProvider);

} catch (error) {

  setError(error.message);

}

};

const handleForgotPassword = async () => {

if (!email) {
  setError("Enter your email address first.");
  return;
}

try {

  await sendPasswordResetEmail(auth, email);

  alert("Password reset email sent!");

} catch (error) {

  setError(error.message);

}

};

return (

<div className="login-page">

  <div className="login-container">

    <div className="login-brand">

      <h1>TED<span>AI</span></h1>

      <p>
        Discover Ideas.
        <br />
        Expand Your Thinking.
      </p>

      <div className="brand-description">
        Your personal AI-powered TED Talk
        recommendation platform.
      </div>

    </div>

    <div className="login-form-section">

      <h2>Welcome Back</h2>

      <p className="login-subtitle">
        Sign in to continue your learning journey.
      </p>

      <form onSubmit={handleEmailLogin}>

        <label>Email Address</label>

        <input
          type="email"
          placeholder="Enter your email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <label>Password</label>

        <input
          type="password"
          placeholder="Enter your password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <div className="forgot-password">
          <span onClick={handleForgotPassword}>
            Forgot Password?
          </span>
        </div>

        {error && (
          <p className="login-error">{error}</p>
        )}

        <button
          type="submit"
          className="login-button"
          disabled={loading}
        >
          {loading ? "Signing in..." : "Sign In"}
        </button>

      </form>

      <div className="divider">
        <span>OR</span>
      </div>

      <button
        className="google-button"
        onClick={handleGoogleLogin}
      >
        Continue with Google
      </button>

      <p className="signup-text">
        New to TED AI?{" "}
        <span onClick={onSwitchToSignup}>
            Create an account
        </span>
      </p>

    </div>

  </div>

</div>

);

}

export default Login;