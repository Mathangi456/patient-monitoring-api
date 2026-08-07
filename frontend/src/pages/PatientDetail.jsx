import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import api from "../api/axios";

function PatientDetail() {
  const { patientId } = useParams();
  const navigate = useNavigate();

  const [patient, setPatient] = useState(null);
  const [vitals, setVitals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);

  const isLoggedIn = Boolean(localStorage.getItem("token"));

  const [form, setForm] = useState({
    systolic: "",
    diastolic: "",
    heart_rate: "",
    temperature: "",
    spo2: "",
  });
  const [formError, setFormError] = useState("");
  const [saving, setSaving] = useState(false);

  const fetchData = async () => {
    try {
      const [patientRes, vitalsRes] = await Promise.all([
        api.get(`/patient/${patientId}`),
        api.get(`/patient/${patientId}/vitals`),
      ]);
      setPatient(patientRes.data);
      setVitals(vitalsRes.data);
    } catch (err) {
      setError("Could not load patient data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [patientId]);

  const handleFormChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleAddVitals = async (e) => {
    e.preventDefault();
    setFormError("");
    setSaving(true);

    try {
      await api.post(`/patient/${patientId}/vitals`, {
        systolic: Number(form.systolic),
        diastolic: Number(form.diastolic),
        heart_rate: Number(form.heart_rate),
        temperature: Number(form.temperature),
        spo2: Number(form.spo2),
      });
      setForm({
        systolic: "",
        diastolic: "",
        heart_rate: "",
        temperature: "",
        spo2: "",
      });
      setShowForm(false);
      fetchData();
    } catch (err) {
      if (err.response?.status === 401) {
        setFormError("You must be logged in to add vitals.");
      } else {
        setFormError("Could not save vitals. Check the values and try again.");
      }
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteVitals = async (vitalsId) => {
    if (!confirm("Delete this vitals reading?")) return;
    try {
      await api.delete(`/vitals/${vitalsId}`);
      fetchData();
    } catch (err) {
      alert("Could not delete this reading.");
    }
  };

  if (loading) {
    return <div className="text-center mt-10">Loading patient...</div>;
  }

  if (error || !patient) {
    return (
      <div className="text-center mt-10 text-red-600">
        {error || "Patient not found."}
      </div>
    );
  }

  const chartData = vitals.map((v) => ({
    ...v,
    time: new Date(v.recorded_at).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    }),
  }));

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
        <button
          onClick={() => navigate("/patients")}
          className="text-purple-600 hover:underline mb-4 inline-block"
        >
          ← Back to Patients
        </button>

        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-2xl font-bold text-gray-800">
                {patient.name}{" "}
                <span className="text-gray-400 font-normal">
                  ({patient.id})
                </span>
              </h1>
              <p className="text-gray-500 mt-1">
                {patient.city} • {patient.age} yrs • {patient.gender}
              </p>
            </div>
            <span
              className={`px-3 py-1 rounded-full text-sm font-medium ${verdictColor(
                patient.verdict
              )}`}
            >
              {patient.verdict} (BMI {patient.bmi})
            </span>
          </div>
          <div className="grid grid-cols-2 gap-4 mt-4 text-sm text-gray-600">
            <div>Height: {patient.height} m</div>
            <div>Weight: {patient.weight} kg</div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-purple-600">
              Vitals History
            </h2>
            {isLoggedIn && (
              <button
                onClick={() => setShowForm(!showForm)}
                className="bg-purple-600 text-white px-4 py-2 rounded hover:bg-purple-700 transition"
              >
                {showForm ? "Cancel" : "+ Log Vitals"}
              </button>
            )}
          </div>

          {showForm && (
            <form
              onSubmit={handleAddVitals}
              className="bg-gray-50 rounded p-4 mb-6 grid grid-cols-2 md:grid-cols-5 gap-3"
            >
              {formError && (
                <div className="col-span-2 md:col-span-5 bg-red-100 text-red-700 text-sm p-2 rounded">
                  {formError}
                </div>
              )}
              <div>
                <label className="block text-xs text-gray-500 mb-1">
                  Systolic
                </label>
                <input
                  name="systolic"
                  type="number"
                  value={form.systolic}
                  onChange={handleFormChange}
                  className="w-full border border-gray-300 rounded px-2 py-1"
                  required
                />
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">
                  Diastolic
                </label>
                <input
                  name="diastolic"
                  type="number"
                  value={form.diastolic}
                  onChange={handleFormChange}
                  className="w-full border border-gray-300 rounded px-2 py-1"
                  required
                />
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">
                  Heart Rate
                </label>
                <input
                  name="heart_rate"
                  type="number"
                  value={form.heart_rate}
                  onChange={handleFormChange}
                  className="w-full border border-gray-300 rounded px-2 py-1"
                  required
                />
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">
                  Temp (°C)
                </label>
                <input
                  name="temperature"
                  type="number"
                  step="0.1"
                  value={form.temperature}
                  onChange={handleFormChange}
                  className="w-full border border-gray-300 rounded px-2 py-1"
                  required
                />
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">
                  SpO2 (%)
                </label>
                <input
                  name="spo2"
                  type="number"
                  value={form.spo2}
                  onChange={handleFormChange}
                  className="w-full border border-gray-300 rounded px-2 py-1"
                  required
                />
              </div>
              <button
                type="submit"
                disabled={saving}
                className="col-span-2 md:col-span-5 bg-purple-600 text-white py-2 rounded hover:bg-purple-700 transition disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save Reading"}
              </button>
            </form>
          )}

          {vitals.length === 0 ? (
            <p className="text-gray-500 text-sm">
              No vitals recorded yet for this patient.
            </p>
          ) : (
            <>
              <ResponsiveContainer width="100%" height={280}>
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="time" tick={{ fontSize: 11 }} />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="systolic" stroke="#aa3bff" name="Systolic" />
                  <Line type="monotone" dataKey="diastolic" stroke="#c084fc" name="Diastolic" />
                  <Line type="monotone" dataKey="heart_rate" stroke="#f87171" name="Heart Rate" />
                  <Line type="monotone" dataKey="spo2" stroke="#4ade80" name="SpO2" />
                </LineChart>
              </ResponsiveContainer>

              <table className="w-full text-left text-sm mt-6">
                <thead className="border-b text-gray-500">
                  <tr>
                    <th className="p-2">Date</th>
                    <th className="p-2">BP</th>
                    <th className="p-2">HR</th>
                    <th className="p-2">Temp</th>
                    <th className="p-2">SpO2</th>
                    {isLoggedIn && <th className="p-2"></th>}
                  </tr>
                </thead>
                <tbody>
                  {[...vitals].reverse().map((v) => (
                    <tr key={v.id} className="border-b hover:bg-gray-50">
                      <td className="p-2">
                        {new Date(v.recorded_at).toLocaleString("en-IN")}
                      </td>
                      <td className="p-2">{v.systolic}/{v.diastolic} mmHg</td>
                      <td className="p-2">{v.heart_rate} bpm</td>
                      <td className="p-2">{v.temperature}°C</td>
                      <td className="p-2">{v.spo2}%</td>
                      {isLoggedIn && (
                        <td className="p-2">
                          <button
                            onClick={() => handleDeleteVitals(v.id)}
                            className="text-red-600 hover:underline text-xs"
                          >
                            Delete
                          </button>
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default PatientDetail;
