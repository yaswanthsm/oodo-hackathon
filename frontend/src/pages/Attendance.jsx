import { useCallback, useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import API from "../api";
import { ArrowLeft, CalendarDays } from "lucide-react";

const attendanceStatuses = [
  ["present", "Present"],
  ["absent", "Absent"],
  ["half_day", "Half-day"],
  ["leave", "Leave"],
];

export default function Attendance() {
  const { isAdmin } = useAuth();
  const [records, setRecords] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [summary, setSummary] = useState(null);
  const [view, setView] = useState("daily");
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().slice(0, 10));
  const [today, setToday] = useState(null);
  const navigate = useNavigate();

  const filterByView = useCallback((data) => {
    if (view === "daily") return data.filter((record) => String(record.date) === selectedDate);
    const end = new Date(`${selectedDate}T00:00:00`);
    const start = new Date(end);
    start.setDate(start.getDate() - 6);
    return data.filter((record) => {
      const date = new Date(`${record.date}T00:00:00`);
      return date >= start && date <= end;
    });
  }, [selectedDate, view]);

  const loadAttendance = useCallback(async () => {
    try {
      if (isAdmin) {
        const endpoint = view === "daily" ? `/attendance/all?date_str=${selectedDate}` : "/attendance/all";
        const { data } = await API.get(endpoint);
        setRecords(filterByView(data));
      } else {
        const date = new Date(`${selectedDate}T00:00:00`);
        const monthRequests = [API.get(`/attendance/my?month=${date.getMonth() + 1}&year=${date.getFullYear()}`)];
        if (view === "weekly") {
          const weekStart = new Date(date);
          weekStart.setDate(weekStart.getDate() - 6);
          if (weekStart.getMonth() !== date.getMonth() || weekStart.getFullYear() !== date.getFullYear()) {
            monthRequests.push(API.get(`/attendance/my?month=${weekStart.getMonth() + 1}&year=${weekStart.getFullYear()}`));
          }
        }
        const responses = await Promise.all(monthRequests);
        setRecords(filterByView(responses.flatMap((response) => response.data)));
        const { data: sum } = await API.get(`/attendance/my/summary?month=${date.getMonth() + 1}&year=${date.getFullYear()}`);
        setSummary(sum);
      }
    } catch (err) { console.error(err); }
  }, [filterByView, isAdmin, selectedDate, view]);

  const loadEmployees = useCallback(async () => {
    try { const { data } = await API.get("/employees/"); setEmployees(data); } catch (err) { console.error(err); }
  }, []);

  const buildDailyAdminRecords = (data) => {
    const recordsByUser = new Map(data.map((record) => [record.user_id, record]));
    return employees.map((employee) => recordsByUser.get(employee.id) || {
      id: `empty-${employee.id}-${selectedDate}`,
      user_id: employee.id,
      date: selectedDate,
      check_in: null,
      check_out: null,
      work_hours: 0,
      status: "absent",
    });
  };

  const loadToday = useCallback(async () => {
    try {
      const { data } = await API.get("/attendance/today");
      setToday(data);
    } catch (err) { console.error(err); }
  }, []);

  useEffect(() => { loadAttendance(); loadToday(); if (isAdmin) loadEmployees(); }, [isAdmin, loadAttendance, loadEmployees, loadToday]);

  const handleCheckIn = async () => {
    try { await API.post("/attendance/checkin"); loadToday(); loadAttendance(); }
    catch (err) { alert(err.response?.data?.detail); }
  };

  const handleCheckOut = async () => {
    try { await API.post("/attendance/checkout"); loadToday(); loadAttendance(); }
    catch (err) { alert(err.response?.data?.detail); }
  };

  const handleStatusChange = async (record, status) => {
    try {
      await API.put(`/attendance/${record.user_id}/status`, null, { params: { date_str: record.date, status } });
      loadAttendance();
    } catch (err) { alert(err.response?.data?.detail || "Unable to update attendance status"); }
  };

  const visibleRecords = isAdmin && view === "daily" ? buildDailyAdminRecords(records) : records;

  return (
    <div className="app-layout">
      <nav className="navbar">
        <div className="nav-brand"><ArrowLeft onClick={() => navigate("/dashboard")} style={{cursor:"pointer"}} /> Attendance</div>
      </nav>
      <main className="main-content">
        <div className="attendance-controls">
          <CalendarDays size={20} />
          <div className="attendance-views">
            <button className={view === "daily" ? "active" : ""} onClick={() => setView("daily")}>Daily</button>
            <button className={view === "weekly" ? "active" : ""} onClick={() => setView("weekly")}>Weekly</button>
          </div>
          <label className="attendance-date">As of <input type="date" value={selectedDate} onChange={(event) => setSelectedDate(event.target.value)} /></label>
        </div>

        {!isAdmin && summary && (
          <div className="attendance-summary">
            <div className="sum-card"><h4>{summary.days_present}</h4><p>Present</p></div>
            <div className="sum-card"><h4>{summary.days_leave}</h4><p>Leave</p></div>
            <div className="sum-card"><h4>{summary.total_work_hours}h</h4><p>Work Hours</p></div>
          </div>
        )}

        {!isAdmin && <div className="checkin-section">
          {!today?.check_in && <button className="btn-checkin" onClick={handleCheckIn}>Check In →</button>}
          {today?.check_in && !today?.check_out && <><span>Checked in at {today.check_in}</span><button className="btn-checkout" onClick={handleCheckOut}>Check Out →</button></>}
          {today?.check_out && <span className="checked-out">Done - {today.work_hours}h worked</span>}
        </div>}

        <table className="attendance-table">
          <thead>
            <tr>
              {isAdmin && <th>Employee</th>}
              <th>Date</th><th>Check In</th><th>Check Out</th><th>Work Hours</th><th>Status</th>
            </tr>
          </thead>
          <tbody>
            {visibleRecords.map((r, i) => (
              <tr key={i}>
                {isAdmin && <td>{employees.find((employee) => employee.id === r.user_id)?.first_name || `Employee #${r.user_id}`}</td>}
                <td>{r.date}</td>
                <td>{r.check_in || "-"}</td>
                <td>{r.check_out || "-"}</td>
                <td>{r.work_hours}h</td>
                <td>
                  {isAdmin ? (
                    <select value={r.status} onChange={(event) => handleStatusChange(r, event.target.value)} aria-label={`Status for ${r.date}`}>
                      {attendanceStatuses.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                  ) : (
                    <span className={`status-badge ${r.status}`}>{attendanceStatuses.find(([value]) => value === r.status)?.[1] || r.status}</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </main>
    </div>
  );
}
