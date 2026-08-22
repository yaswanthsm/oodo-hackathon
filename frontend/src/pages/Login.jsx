import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed");
    }
  };

  const handleGoogleLogin = () => {
    setError("Google login is ready in the UI. Add a Google OAuth client ID to enable sign-in.");
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-logo">
          <img src="/nexora-logo.svg" alt="Nexora AI" />
        </div>
        <h2>Sign In</h2>
        {error && <div className="error-msg">{error}</div>}
        <button type="button" className="btn-google" onClick={handleGoogleLogin}>
          <span className="google-mark">G</span> Continue with Google
        </button>
        <div className="auth-divider"><span>or</span></div>
        <form onSubmit={handleSubmit}>
          <label>Login ID or Email</label>
          <input value={email} onChange={(e) => setEmail(e.target.value)} required />
          <label>Password</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <button type="submit" className="btn-primary">Sign In</button>
        </form>
        <p className="auth-link">Don't have an Account? <Link to="/signup">Sign Up</Link></p>
      </div>
    </div>
  );
}
