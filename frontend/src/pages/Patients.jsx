import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api/axios";
import PatientForm from "../components/PatientForm";

function Patients() {
  const [patients, setPatients] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingPatient, setEditingPatient] = useState(null);
  const navigate = useNavigate();

  const [filters, setFilters] = useState({ city: "", gender: "", verdict: "" });

  const isLoggedIn = Boolean(localStorage.getItem("token"));

  const fetchPatients = async () => {
    setLoading(true);
    try {
      const hasFilters = filters.city || filters.gender || filters.verdict;
      const url = hasFilters ? "/filter" : "/view";
      const params = hasFilters
        ? {
            ...(filters.city && { city: filters.city }),
            ...(filters.gender && { gender: filters.gender }),
            ...(filters.verdict && { verdict: filters.verdict }),
          }
        : {};

      const response = await api.get(url, { params });
      setPatients(response.data);
      setError("");
    } catch (err) {
      setError("Could not load patients.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPatients();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleFilterChange = (e) => {
    setFilters({ ...filters, [e.target.name]: e.target.value });
  };

  const handleApplyFilters = (e) => {
    e.preventDefault();
    fetchPatients();
  };

  const handleClearFilters = () => {
    setFilters({ city: "", gender: "", verdict: "" });
    setTimeout(fetchPatients, 0);
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  const handleAddClick = () => {
    setEditingPatient(null);
    setShowForm(true);
  };

  const handleEditClick = (patient) => {
    setEditingPatient(patient);
    setShowForm(true);
  };

  const handleDelete = async (patientId) => {
    if (!confirm(`Delete patient ${patientId}? This cannot be undone.`)) {
      return;
    }
    try {
      await api.delete(`/delete/${patientId}`);
      fetchPatients();
    } catch (err) {
      alert("Could not delete patient. You may need to log in again.");
    }
  };

  const handleFormSaved = () => {
    setShowForm(false);
    setEditingPatient(null);
    fetchPatients();
  };

  const verdictColor = (verdict) => {
    switch (verdict) {
      case "Underweight":
        return "bg-blue-100 text-blue-700";
      case "Normal":
        return "bg-green-100 text-green-700";
      case "Overweight":
        return "bg-yellow-100 text-yellow-700";
      case "Obese":
        return "bg-red-100 text-red-700";
      default:
        return "bg-gray-100 text-gray-700";
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold text-purple-600">
            Patient Monitoring System
          </h1>
          <div className="flex gap-2">
            <button
              onClick={() => navigate("/dashboard")}
              className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700 transition"
            >
              📊 Dashboard
            </button>
            {isLoggedIn ? (
              <>
                <button
                  onClick={handleAddClick}
                  className="bg-purple-600 text-white px-4 py-2 rounded hover:bg-purple-700 transition"
                >
                  + Add Patient
                </button>
                <button
                  onClick={handleLogout}
                  className="bg-gray-700 text-white px-4 py-2 rounded hover:bg-gray-800 transition"
                >
                  Logout
                </button>
              </>
            ) : (
              <button
                onClick={() => navigate("/login")}
                className="bg-purple-600 text-white px-4 py-2 rounded hover:bg-purple-700 transition"
              >
                Login
              </button>
            )}
          </div>
        </div>

        {/* Filter bar */}
        <form
          onSubmit={handleApplyFilters}
          className="bg-white rounded-lg shadow p-4 mb-4 flex flex-wrap gap-3 items-end"
        >
          <div>
            <label className="block text-xs text-gray-500 mb-1">City</label>
            <input
              name="city"
              value={filters.city}
              onChange={handleFilterChange}
              placeholder="e.g. Pune"
              className="border border-gray-300 rounded px-3 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">Gender</label>
            <select
              name="gender"
              value={filters.gender}
              onChange={handleFilterChange}
              className="border border-gray-300 rounded px-3 py-1.5 text-sm"
            >
              <option value="">Any</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
              <option value="Other">Other</option>
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">
              BMI Verdict
            </label>
            <select
              name="verdict"
              value={filters.verdict}
              onChange={handleFilterChange}
              className="border border-gray-300 rounded px-3 py-1.5 text-sm"
            >
              <option value="">Any</option>
              <option value="Underweight">Underweight</option>
              <option value="Normal">Normal</option>
              <option value="Overweight">Overweight</option>
              <option value="Obese">Obese</option>
            </select>
          </div>
          <button
            type="submit"
            className="bg-purple-600 text-white px-4 py-1.5 rounded text-sm hover:bg-purple-700 transition"
          >
            Apply Filters
          </button>
          <button
            type="button"
            onClick={handleClearFilters}
            className="bg-gray-200 text-gray-700 px-4 py-1.5 rounded text-sm hover:bg-gray-300 transition"
          >
            Clear
          </button>
        </form>

        {error && (
          <div className="bg-red-100 text-red-700 p-3 rounded mb-4">
            {error}
          </div>
        )}

        {loading ? (
          <div className="text-center mt-10">Loading patients...</div>
        ) : (
          <div className="bg-white rounded-lg shadow overflow-hidden">
            <table className="w-full text-left">
              <thead className="bg-gray-50 border-b">
                <tr>
                  <th className="p-3">ID</th>
                  <th className="p-3">Name</th>
                  <th className="p-3">City</th>
                  <th className="p-3">Age</th>
                  <th className="p-3">Gender</th>
                  <th className="p-3">BMI</th>
                  <th className="p-3">Verdict</th>
                  {isLoggedIn && <th className="p-3">Actions</th>}
                </tr>
              </thead>
              <tbody>
                {patients.length === 0 ? (
                  <tr>
                    <td
                      colSpan={isLoggedIn ? 8 : 7}
                      className="p-6 text-center text-gray-400"
                    >
                      No patients match these filters.
                    </td>
                  </tr>
                ) : (
                  patients.map((p) => (
                    <tr key={p.id} className="border-b hover:bg-gray-50">
                      <td className="p-3">{p.id}</td>
                      <td className="p-3">
                        <button
                          onClick={() => navigate(`/patient/${p.id}`)}
                          className="text-purple-600 hover:underline font-medium"
                        >
                          {p.name}
                        </button>
                      </td>
                      <td className="p-3">{p.city}</td>
                      <td className="p-3">{p.age}</td>
                      <td className="p-3">{p.gender}</td>
                      <td className="p-3">{p.bmi}</td>
                      <td className="p-3">
                        <span
                          className={`px-2 py-1 rounded text-sm ${verdictColor(
                            p.verdict
                          )}`}
                        >
                          {p.verdict}
                        </span>
                      </td>
                      {isLoggedIn && (
                        <td className="p-3">
                          <button
                            onClick={() => handleEditClick(p)}
                            className="text-purple-600 hover:underline mr-3"
                          >
                            Edit
                          </button>
                          <button
                            onClick={() => handleDelete(p.id)}
                            className="text-red-600 hover:underline"
                          >
                            Delete
                          </button>
                        </td>
                      )}
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {showForm && (
        <PatientForm
          patient={editingPatient}
          onClose={() => setShowForm(false)}
          onSaved={handleFormSaved}
        />
      )}
    </div>
  );
}

export default Patients;


