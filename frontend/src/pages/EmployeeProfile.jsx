import { useCallback, useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import API from "../api";
import { ArrowLeft } from "lucide-react";

export default function EmployeeProfile() {
  const { id } = useParams();
  const { isAdmin } = useAuth();
  const [profile, setProfile] = useState(null);
  const [tab, setTab] = useState("private");
  const [salary, setSalary] = useState(null);
  const [editing, setEditing] = useState(false);
  const [editForm, setEditForm] = useState({});
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const loadProfile = useCallback(async () => {
    setLoading(true);
    setMessage("");
    try {
      const url = id ? `/employees/${id}/profile` : "/employees/me/profile";
      const { data } = await API.get(url);
      setProfile(data);
      setEditForm({ ...data, ...data.user });
    } catch (err) {
      console.error(err);
      setProfile(null);
      setMessage(err.response?.data?.detail || "Unable to load profile.");
    } finally {
      setLoading(false);
    }
  }, [id]);

  const loadSalary = useCallback(async () => {
    setSalary(null);
    try {
      const endpoint = id && isAdmin ? `/payroll/${id}` : "/payroll/me";
      const { data } = await API.get(endpoint);
      setSalary(data);
    } catch (err) {
      if (err.response?.status !== 404) console.error(err);
    }
  }, [id, isAdmin]);

  useEffect(() => { loadProfile(); loadSalary(); }, [loadProfile, loadSalary]);

  const handleSave = async (event) => {
    event.preventDefault();
    try {
      const endpoint = id ? `/employees/${id}/profile` : "/employees/me/profile";
      const fields = isAdmin && id
        ? ["first_name", "last_name", "email", "phone", "role", "department", "designation", "manager_id", "location", "is_active", "date_of_joining", "date_of_birth", "gender", "marital_status", "address", "bank_name", "account_number", "ifsc_code", "pan_number", "documents", "profile_picture"]
        : ["phone", "address", "profile_picture"];
      const payload = Object.fromEntries(fields.filter((field) => editForm[field] !== undefined).map((field) => [field, editForm[field] === "" ? null : editForm[field]]));
      const { data } = await API.put(endpoint, payload);
      setProfile(data);
      setEditForm({ ...data, ...data.user });
      setEditing(false);
      setMessage("Profile updated successfully.");
    } catch (err) {
      setMessage(err.response?.data?.detail || "Profile update failed.");
    }
  };

  const handleChange = (event) => setEditForm({ ...editForm, [event.target.name]: event.target.value });

  if (loading) return <div className="app-layout"><main className="main-content">Loading...</main></div>;
  if (!profile) return <div className="app-layout"><main className="main-content"><div className="error-msg">{message || "Profile not found."}</div></main></div>;

  const user = profile.user || {};
  const firstName = user.first_name || "";
  const lastName = user.last_name || "";
  const initials = `${firstName.charAt(0)}${lastName.charAt(0)}` || "?";

  return (
    <div className="app-layout">
      <nav className="navbar">
        <div className="nav-brand"><ArrowLeft onClick={() => navigate(-1)} style={{cursor:"pointer"}} /> {id ? "Employee Profile" : "My Profile"}</div>
      </nav>
      <main className="main-content">
        <div className="profile-header">
          {user.profile_picture ? <img className="profile-avatar profile-image" src={user.profile_picture} alt="Profile" /> : <div className="profile-avatar">{initials}</div>}
          <div>
            <h2>{firstName} {lastName}</h2>
            <p>Login ID: {user.login_id || "N/A"}</p>
            <p>Email: {user.email || "N/A"}</p>
            <p>Phone: {user.phone || "N/A"}</p>
          </div>
          <button className="btn-primary profile-edit-button" onClick={() => setEditing(!editing)}>{editing ? "Cancel" : "Edit Profile"}</button>
        </div>

        {message && <div className="info-msg">{message}</div>}

        {editing && <form className="create-form profile-editor" onSubmit={handleSave}>
          <h3>{isAdmin && id ? "Edit Employee Details" : "Edit My Profile"}</h3>
          <div className="form-grid">
            {isAdmin && id && <>
              <div><label>First Name</label><input name="first_name" value={editForm.first_name || ""} onChange={handleChange} required /></div>
              <div><label>Last Name</label><input name="last_name" value={editForm.last_name || ""} onChange={handleChange} required /></div>
              <div><label>Email</label><input type="email" name="email" value={editForm.email || ""} onChange={handleChange} required /></div>
              <div><label>Role</label><select name="role" value={editForm.role || "employee"} onChange={handleChange}><option value="employee">Employee</option><option value="hr">HR</option></select></div>
              <div><label>Department</label><input name="department" value={editForm.department || ""} onChange={handleChange} /></div>
              <div><label>Designation</label><input name="designation" value={editForm.designation || ""} onChange={handleChange} /></div>
              <div><label>Location</label><input name="location" value={editForm.location || ""} onChange={handleChange} /></div>
              <div><label>Date of Joining</label><input type="date" name="date_of_joining" value={editForm.date_of_joining || ""} onChange={handleChange} required /></div>
              <div><label>Date of Birth</label><input type="date" name="date_of_birth" value={editForm.date_of_birth || ""} onChange={handleChange} /></div>
              <div><label>Gender</label><input name="gender" value={editForm.gender || ""} onChange={handleChange} /></div>
              <div><label>Marital Status</label><input name="marital_status" value={editForm.marital_status || ""} onChange={handleChange} /></div>
              <div><label>Bank Name</label><input name="bank_name" value={editForm.bank_name || ""} onChange={handleChange} /></div>
              <div><label>Account Number</label><input name="account_number" value={editForm.account_number || ""} onChange={handleChange} /></div>
              <div><label>IFSC Code</label><input name="ifsc_code" value={editForm.ifsc_code || ""} onChange={handleChange} /></div>
              <div><label>PAN Number</label><input name="pan_number" value={editForm.pan_number || ""} onChange={handleChange} /></div>
            </>}
            <div><label>Phone</label><input name="phone" value={editForm.phone || ""} onChange={handleChange} /></div>
            <div><label>Address</label><input name="address" value={editForm.address || ""} onChange={handleChange} /></div>
            <div><label>Profile Picture URL</label><input name="profile_picture" value={editForm.profile_picture || ""} onChange={handleChange} /></div>
            {isAdmin && id && <div><label>Documents (URLs, comma separated)</label><input name="documents" value={editForm.documents || ""} onChange={handleChange} /></div>}
          </div>
          <button type="submit" className="btn-primary">Save Changes</button>
        </form>}

        <div className="profile-tabs">
          <button className={tab === "private" ? "active" : ""} onClick={() => setTab("private")}>Private Info</button>
          <button className={tab === "salary" ? "active" : ""} onClick={() => { setTab("salary"); loadSalary(); }}>Salary Info</button>
        </div>

        {tab === "private" && (
          <div className="profile-details">
            <div className="detail-row"><span>Department:</span><span>{profile.department || "N/A"}</span></div>
            <div className="detail-row"><span>Designation:</span><span>{profile.designation || "N/A"}</span></div>
            <div className="detail-row"><span>Location:</span><span>{profile.location || "N/A"}</span></div>
            <div className="detail-row"><span>Date of Joining:</span><span>{profile.date_of_joining}</span></div>
            <div className="detail-row"><span>Gender:</span><span>{profile.gender || "N/A"}</span></div>
            <div className="detail-row"><span>Marital Status:</span><span>{profile.marital_status || "N/A"}</span></div>
            <div className="detail-row"><span>Address:</span><span>{profile.address || "N/A"}</span></div>
            <div className="detail-row"><span>PAN:</span><span>{profile.pan_number || "N/A"}</span></div>
            <div className="detail-row"><span>Bank:</span><span>{profile.bank_name || "N/A"}</span></div>
            <div className="detail-row"><span>Account No:</span><span>{profile.account_number || "N/A"}</span></div>
            <div className="detail-row"><span>Documents:</span><span className="document-list">{profile.documents ? profile.documents.split(",").map((document, index) => { const url = document.trim(); return <a key={`${url}-${index}`} href={url} target="_blank" rel="noreferrer">Document {index + 1}</a>; }) : "No documents added"}</span></div>
          </div>
        )}

        {tab === "salary" && salary && (
          <div className="salary-details">
            <h3>Salary Information</h3>
            <div className="salary-grid">
              <div className="salary-card earning">
                <h4>Earnings</h4>
                <div className="detail-row"><span>Basic Salary:</span><span>₹{salary.basic_salary}</span></div>
                <div className="detail-row"><span>HRA:</span><span>₹{salary.house_rent_allowance}</span></div>
                <div className="detail-row"><span>Standard Allowance:</span><span>₹{salary.standard_allowance}</span></div>
                <div className="detail-row"><span>Performance Bonus:</span><span>₹{salary.performance_bonus}</span></div>
                <div className="detail-row"><span>Leave Travel:</span><span>₹{salary.leave_travel_allowance}</span></div>
                <div className="detail-row"><span>Fixed Allowance:</span><span>₹{salary.fixed_allowance}</span></div>
              </div>
              <div className="salary-card deduction">
                <h4>Deductions</h4>
                <div className="detail-row"><span>PF (Employee):</span><span>₹{salary.pf_employee}</span></div>
                <div className="detail-row"><span>PF (Employer):</span><span>₹{salary.pf_employer}</span></div>
                <div className="detail-row"><span>Professional Tax:</span><span>₹{salary.professional_tax}</span></div>
              </div>
            </div>
            <div className="net-salary">Net Salary: ₹{salary.net_salary}</div>
          </div>
        )}
        {tab === "salary" && !salary && <p>Salary not configured for this employee.</p>}
      </main>
    </div>
  );
}
