import { useCallback, useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import API from "../api";
import { Users, Clock, Calendar, LogOut, User, ClipboardList, CheckCircle2, AlertCircle } from "lucide-react";

export default function Dashboard() {
  const { user, logout, isAdmin } = useAuth();
  const [employees, setEmployees] = useState([]);
  const [attendance, setAttendance] = useState(null);
  const [allAttendance, setAllAttendance] = useState([]);
  const [leaves, setLeaves] = useState([]);
  const [selectedEmployee, setSelectedEmployee] = useState("all");
  const [showMenu, setShowMenu] = useState(false);
  const navigate = useNavigate();

  const loadEmployees = useCallback(async () => {
    try {
      const { data } = await API.get("/employees/");
      setEmployees(data);
    } catch (err) { console.error(err); }
  }, []);

  const loadTodayAttendance = useCallback(async () => {
    try {
      const { data } = await API.get("/attendance/today");
      setAttendance(data);
    } catch (err) { console.error(err); }
  }, []);

  const loadAdminAttendance = useCallback(async () => {
    try {
      const { data } = await API.get("/attendance/all");
      setAllAttendance(data);
    } catch (err) { console.error(err); }
  }, []);

  const loadAdminLeaves = useCallback(async () => {
    try {
      const { data } = await API.get("/leaves/all");
      setLeaves(data);
    } catch (err) { console.error(err); }
  }, []);

  const loadEmployeeLeaves = useCallback(async () => {
    try {
      const { data } = await API.get("/leaves/my");
      setLeaves(data);
    } catch (err) { console.error(err); }
  }, []);

  useEffect(() => {
    loadEmployees();
    loadTodayAttendance();
    if (isAdmin) {
      loadAdminAttendance();
      loadAdminLeaves();
    } else {
      loadEmployeeLeaves();
    }
  }, [isAdmin, loadAdminAttendance, loadAdminLeaves, loadEmployeeLeaves, loadEmployees, loadTodayAttendance]);

  const handleCheckIn = async () => {
    try {
      await API.post("/attendance/checkin");
      loadTodayAttendance();
    } catch (err) { alert(err.response?.data?.detail || "Check-in failed"); }
  };

  const handleCheckOut = async () => {
    try {
      await API.post("/attendance/checkout");
      loadTodayAttendance();
    } catch (err) { alert(err.response?.data?.detail || "Check-out failed"); }
  };

  const handleLeaveAction = async (leaveId, action) => {
    try {
      await API.put(`/leaves/${leaveId}/action`, { action, comment: "" });
      loadAdminLeaves();
    } catch (err) { alert(err.response?.data?.detail || "Unable to update leave request"); }
  };

  const selectedAttendance = selectedEmployee === "all"
    ? allAttendance
    : allAttendance.filter((record) => record.user_id === Number(selectedEmployee));
  const selectedLeaves = selectedEmployee === "all"
    ? leaves
    : leaves.filter((leave) => leave.user_id === Number(selectedEmployee));

  return (
    <div className="app-layout">
      <nav className="navbar">
        <div className="nav-brand">
          <img className="nav-logo" src="/nexora-logo.svg" alt="Nexora AI" />
          <span>Nexora AI</span>
        </div>
        <div className="nav-links">
          {isAdmin && <button onClick={() => navigate("/employees")}><Users size={16} /> Employees</button>}
          <button onClick={() => navigate("/attendance")}><Clock size={16} /> Attendance</button>
          <button onClick={() => navigate("/leaves")}><Calendar size={16} /> Time Off</button>
           <button onClick={() => navigate("/payroll")}>Payroll</button>
        </div>
        <div className="nav-user">
          <div className="avatar-btn" onClick={() => setShowMenu(!showMenu)}>
            <User size={20} />
          </div>
          {showMenu && (
            <div className="dropdown-menu">
              <button onClick={() => { navigate("/profile"); setShowMenu(false); }}>My Profile</button>
              <button onClick={logout}><LogOut size={14} /> Log Out</button>
            </div>
          )}
        </div>
      </nav>

      <main className="main-content">
        <div className="dashboard-header">
          <h2>Welcome, {user?.first_name}!</h2>
          <div className="checkin-actions">
            {!attendance?.check_in && (
              <button className="btn-checkin" onClick={handleCheckIn}>Check In →</button>
            )}
            {attendance?.check_in && !attendance?.check_out && (
              <>
                <span className="checked-in">Checked in at {attendance.check_in}</span>
                <button className="btn-checkout" onClick={handleCheckOut}>Check Out →</button>
              </>
            )}
            {attendance?.check_out && (
              <span className="checked-out">Work hours: {attendance.work_hours}h</span>
            )}
          </div>
        </div>

        {isAdmin && (
          <>
            <div className="dashboard-toolbar">
              <div>
                <p className="eyebrow">Admin / HR workspace</p>
                <h3>Team overview</h3>
              </div>
              <label className="employee-selector">
                <span>View employee</span>
                <select value={selectedEmployee} onChange={(event) => setSelectedEmployee(event.target.value)}>
                  <option value="all">All employees</option>
                  {employees.map((employee) => <option key={employee.id} value={employee.id}>{employee.first_name} {employee.last_name}</option>)}
                </select>
              </label>
            </div>
            <div className="employee-grid">
            {employees.map((emp) => (
              <div key={emp.id} className={`employee-card ${selectedEmployee === String(emp.id) ? "selected" : ""}`} onClick={() => setSelectedEmployee(String(emp.id))}>
                <div className="card-header">
                  <div className="status-dot green"></div>
                </div>
                <div className="card-avatar">
                  <User size={40} />
                </div>
                <p className="card-name">{emp.first_name} {emp.last_name}</p>
                <p className="card-id">{emp.login_id}</p>
              </div>
            ))}
            </div>
            <div className="dashboard-sections">
              <section className="dashboard-panel">
                <div className="panel-heading"><div><p className="eyebrow">Live records</p><h3>Attendance records</h3></div><Clock size={20} /></div>
                <div className="dashboard-table-wrap">
                  <table className="dashboard-table"><thead><tr><th>Employee</th><th>Date</th><th>Check in</th><th>Status</th></tr></thead><tbody>
                    {selectedAttendance.slice(0, 8).map((record) => <tr key={record.id}><td>{employees.find((employee) => employee.id === record.user_id)?.first_name || `Employee #${record.user_id}`}</td><td>{record.date}</td><td>{record.check_in || "-"}</td><td><span className={`status-badge ${record.status}`}>{record.status}</span></td></tr>)}
                    {!selectedAttendance.length && <tr><td colSpan="4" className="empty-state">No attendance records found.</td></tr>}
                  </tbody></table>
                </div>
              </section>
              <section className="dashboard-panel">
                <div className="panel-heading"><div><p className="eyebrow">Needs review</p><h3>Leave approvals</h3></div><ClipboardList size={20} /></div>
                <div className="dashboard-table-wrap"><table className="dashboard-table"><thead><tr><th>Employee</th><th>Dates</th><th>Status</th><th>Action</th></tr></thead><tbody>
                  {selectedLeaves.slice(0, 8).map((leave) => <tr key={leave.id}><td>{leave.employee_name}</td><td>{leave.start_date} to {leave.end_date}</td><td><span className={`status-badge ${leave.status}`}>{leave.status}</span></td><td>{leave.status === "pending" ? <span className="action-btns"><button className="btn-approve" title="Approve leave" onClick={() => handleLeaveAction(leave.id, "approve")}><CheckCircle2 size={14} /></button><button className="btn-reject" title="Reject leave" onClick={() => handleLeaveAction(leave.id, "reject")}><AlertCircle size={14} /></button></span> : "-"}</td></tr>)}
                  {!selectedLeaves.length && <tr><td colSpan="4" className="empty-state">No leave requests found.</td></tr>}
                </tbody></table></div>
              </section>
            </div>
          </>
        )}

        {!isAdmin && (
          <>
          <div className="employee-summary">
            <div className="summary-card" onClick={() => navigate("/attendance")}>
              <Clock size={32} />
              <h3>Attendance</h3>
              <p>{attendance?.status || "Not checked in"}</p>
            </div>
            <div className="summary-card" onClick={() => navigate("/leaves")}>
              <Calendar size={32} />
              <h3>Leave Requests</h3>
              <p>Apply for leave</p>
            </div>
            <div className="summary-card" onClick={() => navigate("/profile")}>
              <User size={32} />
              <h3>Profile</h3>
              <p>View details</p>
            </div>
            <div className="summary-card" onClick={logout}>
              <LogOut size={32} />
              <h3>Logout</h3>
              <p>End your session</p>
            </div>
          </div>
          <section className="activity-panel">
            <div className="panel-heading"><div><p className="eyebrow">Your workspace</p><h3>Recent activity</h3></div><ClipboardList size={20} /></div>
            {leaves.slice(0, 5).map((leave) => <div className="activity-row" key={leave.id}><span><Calendar size={16} /> Leave request: {leave.leave_type}</span><span className={`status-badge ${leave.status}`}>{leave.status}</span></div>)}
            {attendance && <div className="activity-row"><span><Clock size={16} /> Today: {attendance.check_in ? `Checked in at ${attendance.check_in}` : "Attendance not started"}</span><span className={`status-badge ${attendance.status || "pending"}`}>{attendance.status || "pending"}</span></div>}
            {!leaves.length && !attendance && <p className="empty-state">No recent activity yet.</p>}
          </section>
          </>
        )}
      </main>
    </div>
  );
}
