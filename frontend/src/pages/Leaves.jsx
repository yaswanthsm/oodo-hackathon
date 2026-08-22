import { useCallback, useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import API from "../api";
import { ArrowLeft, Check, X } from "lucide-react";

export default function Leaves() {
  const { isAdmin } = useAuth();
  const [leaves, setLeaves] = useState([]);
  const [leaveTypes, setLeaveTypes] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [comments, setComments] = useState({});
  const [form, setForm] = useState({ leave_type_id: 1, start_date: "", end_date: "", days: 1, remarks: "" });
  const navigate = useNavigate();

  const loadLeaves = useCallback(async () => {
    try {
      const { data } = await API.get(isAdmin ? "/leaves/all" : "/leaves/my");
      setLeaves(data);
    } catch (err) { console.error(err); }
  }, [isAdmin]);

  const loadTypes = async () => {
    try { const { data } = await API.get("/leaves/types"); setLeaveTypes(data); } catch (err) { console.error(err); }
  };

  useEffect(() => { loadLeaves(); loadTypes(); }, [loadLeaves]);

  const handleApply = async (e) => {
    e.preventDefault();
    try {
      await API.post("/leaves/apply", form);
      setShowForm(false);
      loadLeaves();
    } catch (err) { alert(err.response?.data?.detail); }
  };

  const updateForm = (updates) => {
    const nextForm = { ...form, ...updates };
    if (nextForm.start_date && nextForm.end_date) {
      const start = new Date(`${nextForm.start_date}T00:00:00`);
      const end = new Date(`${nextForm.end_date}T00:00:00`);
      if (end >= start) nextForm.days = Math.round((end - start) / 86400000) + 1;
    }
    setForm(nextForm);
  };

  const handleAction = async (leaveId, action) => {
    try {
      const { data } = await API.put(`/leaves/${leaveId}/action`, { action, comment: comments[leaveId] || "" });
      setLeaves((currentLeaves) => currentLeaves.map((leave) => leave.id === leaveId ? data : leave));
      setComments((currentComments) => ({ ...currentComments, [leaveId]: "" }));
    } catch (err) { alert(err.response?.data?.detail); }
  };

  return (
    <div className="app-layout">
      <nav className="navbar">
        <div className="nav-brand"><ArrowLeft onClick={() => navigate("/dashboard")} style={{cursor:"pointer"}} /> Time Off</div>
        {!isAdmin && <button className="btn-primary" onClick={() => setShowForm(!showForm)}>+ New</button>}
      </nav>
      <main className="main-content">
        {showForm && (
          <form className="create-form" onSubmit={handleApply}>
            <h3>Apply for Leave</h3>
            <div className="form-grid">
              <div>
                <label>Leave Type</label>
                <select value={form.leave_type_id} onChange={(e) => setForm({...form, leave_type_id: parseInt(e.target.value)})}>
                  {leaveTypes.map(lt => <option key={lt.id} value={lt.id}>{lt.name} ({lt.days_allowed} days)</option>)}
                </select>
              </div>
              <div><label>Start Date</label><input type="date" value={form.start_date} onChange={(e) => updateForm({ start_date: e.target.value })} required /></div>
              <div><label>End Date</label><input type="date" value={form.end_date} onChange={(e) => updateForm({ end_date: e.target.value })} required /></div>
              <div><label>Days</label><input type="number" min="1" value={form.days} onChange={(e) => setForm({...form, days: parseInt(e.target.value, 10) || 1})} required /></div>
              <div><label>Remarks</label><input value={form.remarks} onChange={(e) => setForm({...form, remarks: e.target.value})} /></div>
            </div>
            <button type="submit" className="btn-primary">Submit</button>
          </form>
        )}

        <table className="leaves-table">
          <thead>
            <tr>
              {isAdmin && <th>Employee</th>}
              <th>Type</th><th>From</th><th>To</th><th>Days</th><th>Status</th><th>Approval Comment</th>
              {isAdmin && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {leaves.map((l) => (
              <tr key={l.id}>
                {isAdmin && <td>{l.employee_name}</td>}
                <td>{l.leave_type}</td>
                <td>{l.start_date}</td>
                <td>{l.end_date}</td>
                <td>{l.days}</td>
                <td><span className={`status-badge ${l.status}`}>{l.status}</span></td>
                <td>{l.approval_comment || "-"}</td>
                {isAdmin && (
                  <td className="action-btns">
                    {l.status === "pending" ? (
                      <>
                        <input className="approval-comment" value={comments[l.id] || ""} onChange={(event) => setComments({ ...comments, [l.id]: event.target.value })} placeholder="Add comment" aria-label={`Comment for ${l.employee_name || "leave request"}`} />
                        <button className="btn-approve" title="Approve leave" onClick={() => handleAction(l.id, "approve")}><Check size={14} /></button>
                        <button className="btn-reject" title="Reject leave" onClick={() => handleAction(l.id, "reject")}><X size={14} /></button>
                      </>
                    ) : "-"}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </main>
    </div>
  );
}
