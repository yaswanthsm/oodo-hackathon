import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Signup() {
  const [form, setForm] = useState({ company_name: "", logo_url: "", name: "", email: "", phone: "", password: "", confirm_password: "" });
  const [error, setError] = useState("");
  const [verificationToken, setVerificationToken] = useState("");
  const [verificationComplete, setVerificationComplete] = useState(false);
  const { signup, verifyEmail } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleLogoChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => setForm((currentForm) => ({ ...currentForm, logo_url: reader.result }));
    reader.readAsDataURL(file);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const data = await signup(form);
      setVerificationToken(data.verification_token);
    } catch (err) {
      setError(err.response?.data?.detail || "Signup failed");
    }
  };

  const handleVerify = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await verifyEmail({ email: form.email, token: verificationToken });
      setVerificationComplete(true);
    } catch (err) {
      setError(err.response?.data?.detail || "Verification failed");
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-logo">
          <img src="/nexora-logo.svg" alt="Nexora AI" />
        </div>
        <h2>{verificationComplete ? "Email Verified" : verificationToken ? "Verify Email" : "Sign Up"}</h2>
        {error && <div className="error-msg">{error}</div>}
        {verificationComplete && <div className="info-msg">Your account is ready. Sign in to continue.</div>}
        {!verificationToken && <form onSubmit={handleSubmit}>
          <label>Company Name</label>
          <input name="company_name" value={form.company_name} onChange={handleChange} required />
          <label>Upload Logo</label>
          <input type="file" accept="image/*" onChange={handleLogoChange} />
          <label>Name</label>
          <input name="name" value={form.name} onChange={handleChange} required />
          <label>Email</label>
          <input type="email" name="email" value={form.email} onChange={handleChange} required />
          <label>Phone</label>
          <input name="phone" value={form.phone} onChange={handleChange} />
          <label>Password</label>
          <input type="password" name="password" value={form.password} onChange={handleChange} minLength={8} pattern="(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[^A-Za-z0-9]).{8,}" title="Use 8+ characters with uppercase, lowercase, number, and special character" required />
          <label>Confirm Password</label>
          <input type="password" name="confirm_password" value={form.confirm_password} onChange={handleChange} minLength={8} required />
          <button type="submit" className="btn-primary">Sign Up</button>
        </form>}
        {verificationToken && !verificationComplete && <form onSubmit={handleVerify}>
          <p className="auth-link">Verification email sent to {form.email}.</p>
          <label>Verification Token</label>
          <input value={verificationToken} onChange={(e) => setVerificationToken(e.target.value)} required />
          <button type="submit" className="btn-primary">Verify Email</button>
        </form>}
        {verificationComplete && <button className="btn-primary" onClick={() => navigate("/login")}>Go to Sign In</button>}
        <p className="auth-link">Already have an account? <Link to="/login">Sign In</Link></p>
      </div>
    </div>
  );
}
