import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import API from "../api";
import { ArrowLeft, Calculator } from "lucide-react";

const salaryFields = [
  ["Basic Salary", "basic_salary"], ["House Rent Allowance", "house_rent_allowance"],
  ["Standard Allowance", "standard_allowance"], ["Performance Bonus", "performance_bonus"],
  ["Leave Travel Allowance", "leave_travel_allowance"], ["Fixed Allowance", "fixed_allowance"],
  ["Employee PF", "pf_employee"], ["Professional Tax", "professional_tax"],
];

const money = (value) => `₹${Number(value || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;

export default function Payroll() {
  const { isAdmin } = useAuth();
  const [salaries, setSalaries] = useState([]);
  const [salary, setSalary] = useState(null);
  const [editingId, setEditingId] = useState(null);
  const [draft, setDraft] = useState({ monthly_wage: "", working_days_per_week: 6, break_time_hours: 1 });
  const [message, setMessage] = useState("");
  const navigate = useNavigate();

  const loadPayroll = useCallback(async () => {
    try {
      if (isAdmin) {
        const { data } = await API.get("/payroll/all/list");
        setSalaries(data);
      } else {
        const { data } = await API.get("/payroll/me");
        setSalary(data);
      }
    } catch (err) {
      if (err.response?.status !== 404) setMessage(err.response?.data?.detail || "Unable to load payroll.");
    }
  }, [isAdmin]);

  useEffect(() => { loadPayroll(); }, [loadPayroll]);

  const handleUpdate = async (userId) => {
    try {
      await API.put(`/payroll/${userId}`, {
        monthly_wage: Number(draft.monthly_wage),
        working_days_per_week: Number(draft.working_days_per_week),
        break_time_hours: Number(draft.break_time_hours),
      });
      setEditingId(null);
      setMessage("Salary structure updated successfully.");
      loadPayroll();
    } catch (err) { setMessage(err.response?.data?.detail || "Unable to update salary structure."); }
  };

  return (
    <div className="app-layout">
      <nav className="navbar"><div className="nav-brand"><ArrowLeft onClick={() => navigate("/dashboard")} style={{ cursor: "pointer" }} /> Payroll</div></nav>
      <main className="main-content">
        {message && <div className="info-msg">{message}</div>}
        {!isAdmin && salary && <section className="salary-details payroll-readonly">
          <div className="panel-heading"><div><p className="eyebrow">Employee payroll</p><h2>Salary structure</h2></div><Calculator size={22} /></div>
          <div className="payroll-summary"><div><span>Monthly wage</span><strong>{money(salary.monthly_wage)}</strong></div><div><span>Yearly wage</span><strong>{money(salary.yearly_wage)}</strong></div><div><span>Net salary</span><strong>{money(salary.net_salary)}</strong></div></div>
          <div className="salary-grid">
            <div className="salary-card earning"><h3>Earnings</h3>{salaryFields.slice(0, 6).map(([label, field]) => <div className="detail-row" key={field}><span>{label}</span><span>{money(salary[field])}</span></div>)}</div>
            <div className="salary-card deduction"><h3>Deductions</h3>{salaryFields.slice(6).map(([label, field]) => <div className="detail-row" key={field}><span>{label}</span><span>{money(salary[field])}</span></div>)}</div>
          </div>
          <p className="payroll-meta">Working days per week: {salary.working_days_per_week} · Break time: {salary.break_time_hours}h</p>
        </section>}
        {!isAdmin && !salary && <div className="empty-state">Salary has not been configured yet.</div>}
        {isAdmin && <div className="dashboard-table-wrap"><table className="payroll-table"><thead><tr><th>Employee</th><th>Login ID</th><th>Monthly</th><th>Yearly</th><th>Basic</th><th>HRA</th><th>Net Salary</th><th>Work Schedule</th><th>Action</th></tr></thead><tbody>
          {salaries.map((entry) => <tr key={entry.login_id}><td>{entry.employee}</td><td>{entry.login_id}</td>{entry.salary ? <><td>{money(entry.salary.monthly_wage)}</td><td>{money(entry.salary.yearly_wage)}</td><td>{money(entry.salary.basic_salary)}</td><td>{money(entry.salary.house_rent_allowance)}</td><td><strong>{money(entry.salary.net_salary)}</strong></td><td>{entry.salary.working_days_per_week} days / {entry.salary.break_time_hours}h break</td></> : <td colSpan="6" className="unconfigured-payroll">Not configured</td>}<td>{editingId === entry.login_id ? <div className="edit-salary edit-payroll"><input type="number" min="1" value={draft.monthly_wage} onChange={(event) => setDraft({ ...draft, monthly_wage: event.target.value })} aria-label="Monthly wage" /><input type="number" min="1" max="7" value={draft.working_days_per_week} onChange={(event) => setDraft({ ...draft, working_days_per_week: event.target.value })} aria-label="Working days per week" /><input type="number" min="0" step="0.25" value={draft.break_time_hours} onChange={(event) => setDraft({ ...draft, break_time_hours: event.target.value })} aria-label="Break time hours" /><button onClick={() => handleUpdate(entry.user_id)}>Save</button></div> : <button onClick={() => { setEditingId(entry.login_id); setDraft({ monthly_wage: entry.salary?.monthly_wage || "", working_days_per_week: entry.salary?.working_days_per_week || 6, break_time_hours: entry.salary?.break_time_hours || 1 }); }}>{entry.salary ? "Edit" : "Configure"}</button>}</td></tr>)}
          {!salaries.length && <tr><td colSpan="9" className="empty-state">No salary structures configured.</td></tr>}
        </tbody></table></div>}
      </main>
    </div>
  );
}
