import { createContext, useContext, useState } from "react";
import API from "../api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem("user");
    return saved ? JSON.parse(saved) : null;
  });
  const loading = false;

  const login = async (identifier, password) => {
    const { data } = await API.post("/auth/login", { identifier, password });
    localStorage.setItem("token", data.access_token);
    localStorage.setItem("user", JSON.stringify(data.user));
    setUser(data.user);
    return data;
  };

  const signup = async (body) => {
    const { data } = await API.post("/auth/signup", body);
    return data;
  };

  const verifyEmail = async (body) => {
    const { data } = await API.post("/auth/verify-email", body);
    return data;
  };

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setUser(null);
  };

  const isCompanyAdmin = user?.role === "admin";
  const isAdmin = isCompanyAdmin || user?.role === "hr";

  return (
    <AuthContext.Provider value={{ user, login, signup, verifyEmail, logout, loading, isAdmin, isCompanyAdmin }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
