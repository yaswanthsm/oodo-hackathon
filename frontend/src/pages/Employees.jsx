import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import API from "../api";
import { useAuth } from "../context/AuthContext";
import { ArrowLeft, User } from "lucide-react";

export default function Employees() {
  const { isCompanyAdmin } = useAuth();
  const [employees, setEmployees] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    first_name: "", last_name: "", email: "", phone: "", role: "employee",
    department: "", designation: "", date_of_joining: "", monthly_wage: ""
  });
  const [msg, setMsg] = useState("");
  const navigate = useNavigate();

  const loadEmployees = async () => {
    const { data } = await API.get("/employees/");
    setEmployees(data);
  };

  useEffect(() => { loadEmployees(); }, []);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleCreate = async (e) => {
    e.preventDefault();
    setMsg("");
    try {
      const payload = { ...form, monthly_wage: form.monthly_wage ? parseFloat(form.monthly_wage) : null };
      await API.post("/auth/create-employee", payload);
      setMsg("Employee created! Check console for temp password.");
      setShowForm(false);
      setForm({ first_name: "", last_name: "", email: "", phone: "", role: "employee", department: "", designation: "", date_of_joining: "", monthly_wage: "" });
      loadEmployees();
    } catch (err) { setMsg(err.response?.data?.detail || "Error"); }
  };

  return (
    <div className="app-layout">
      <nav className="navbar">
        <div className="nav-brand"><ArrowLeft onClick={() => navigate("/dashboard")} style={{cursor:"pointer"}} /> Employees</div>
        {isCompanyAdmin && <button className="btn-primary" onClick={() => setShowForm(!showForm)}>+ New</button>}
      </nav>
      <main className="main-content">
        {msg && <div className="info-msg">{msg}</div>}
        {isCompanyAdmin && showForm && (
          <form className="create-form" onSubmit={handleCreate}>
            <h3>Create Employee</h3>
            <div className="form-grid">
              <div><label>First Name</label><input name="first_name" value={form.first_name} onChange={handleChange} required /></div>
              <div><label>Last Name</label><input name="last_name" value={form.last_name} onChange={handleChange} required /></div>
              <div><label>Email</label><input type="email" name="email" value={form.email} onChange={handleChange} required /></div>
              <div><label>Phone</label><input name="phone" value={form.phone} onChange={handleChange} /></div>
              <div><label>Role</label><select name="role" value={form.role} onChange={handleChange}><option value="employee">Employee</option><option value="hr">HR</option></select></div>
              <div><label>Department</label><input name="department" value={form.department} onChange={handleChange} /></div>
              <div><label>Designation</label><input name="designation" value={form.designation} onChange={handleChange} /></div>
              <div><label>Date of Joining</label><input type="date" name="date_of_joining" value={form.date_of_joining} onChange={handleChange} required /></div>
              <div><label>Monthly Wage</label><input type="number" name="monthly_wage" value={form.monthly_wage} onChange={handleChange} /></div>
            </div>
            <button type="submit" className="btn-primary">Create</button>
          </form>
        )}
        <div className="employee-grid">
          {employees.map((emp) => (
            <div key={emp.id} className="employee-card" onClick={() => navigate(`/employees/${emp.id}`)}>
              <div className="card-header"><div className={`status-dot ${emp.is_active ? "green" : "yellow"}`}></div></div>
              <div className="card-avatar"><User size={40} /></div>
              <p className="card-name">{emp.first_name} {emp.last_name}</p>
              <p className="card-id">{emp.login_id}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
