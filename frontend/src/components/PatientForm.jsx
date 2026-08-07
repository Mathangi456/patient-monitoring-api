import { useState } from "react";
import api from "../api/axios";

function PatientForm({ patient, onClose, onSaved }) {
  const isEditing = Boolean(patient);

  const [form, setForm] = useState({
    id: patient?.id || "",
    name: patient?.name || "",
    city: patient?.city || "",
    age: patient?.age || "",
    gender: patient?.gender || "Male",
    height: patient?.height || "",
    weight: patient?.weight || "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const payload = {
        name: form.name,
        city: form.city,
        age: Number(form.age),
        gender: form.gender,
        height: Number(form.height),
        weight: Number(form.weight),
      };

      if (isEditing) {
        await api.patch(`/update/${patient.id}`, payload);
      } else {
        await api.post("/create", { ...payload, id: form.id });
      }

      onSaved();
    } catch (err) {
      if (err.response?.status === 401) {
        setError("You must be logged in to do this.");
      } else if (err.response?.data?.detail) {
        setError(
          typeof err.response.data.detail === "string"
            ? err.response.data.detail
            : "Please check the form fields."
        );
      } else {
        setError("Something went wrong. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <form
        onSubmit={handleSubmit}
        className="bg-white p-6 rounded-lg shadow-md w-96"
      >
        <h2 className="text-xl font-bold mb-4 text-purple-600">
          {isEditing ? "Edit Patient" : "Add Patient"}
        </h2>

        {error && (
          <div className="bg-red-100 text-red-700 text-sm p-2 rounded mb-3">
            {error}
          </div>
        )}

        {!isEditing && (
          <>
            <label className="block text-sm text-gray-600 mb-1">
              Patient ID
            </label>
            <input
              name="id"
              value={form.id}
              onChange={handleChange}
              placeholder="e.g. P010"
              className="w-full border border-gray-300 rounded px-3 py-2 mb-3"
              required
            />
          </>
        )}

        <label className="block text-sm text-gray-600 mb-1">Name</label>
        <input
          name="name"
          value={form.name}
          onChange={handleChange}
          className="w-full border border-gray-300 rounded px-3 py-2 mb-3"
          required
        />

        <label className="block text-sm text-gray-600 mb-1">City</label>
        <input
          name="city"
          value={form.city}
          onChange={handleChange}
          className="w-full border border-gray-300 rounded px-3 py-2 mb-3"
          required
        />

        <label className="block text-sm text-gray-600 mb-1">Age</label>
        <input
          name="age"
          type="number"
          value={form.age}
          onChange={handleChange}
          className="w-full border border-gray-300 rounded px-3 py-2 mb-3"
          required
        />

        <label className="block text-sm text-gray-600 mb-1">Gender</label>
        <select
          name="gender"
          value={form.gender}
          onChange={handleChange}
          className="w-full border border-gray-300 rounded px-3 py-2 mb-3"
        >
          <option value="Male">Male</option>
          <option value="Female">Female</option>
          <option value="Other">Other</option>
        </select>

        <label className="block text-sm text-gray-600 mb-1">
          Height (meters)
        </label>
        <input
          name="height"
          type="number"
          step="0.01"
          value={form.height}
          onChange={handleChange}
          className="w-full border border-gray-300 rounded px-3 py-2 mb-3"
          required
        />

        <label className="block text-sm text-gray-600 mb-1">
          Weight (kg)
        </label>
        <input
          name="weight"
          type="number"
          step="0.1"
          value={form.weight}
          onChange={handleChange}
          className="w-full border border-gray-300 rounded px-3 py-2 mb-4"
          required
        />

        <div className="flex gap-2">
          <button
            type="submit"
            disabled={loading}
            className="flex-1 bg-purple-600 text-white py-2 rounded hover:bg-purple-700 transition disabled:opacity-50"
          >
            {loading ? "Saving..." : "Save"}
          </button>
          <button
            type="button"
            onClick={onClose}
            className="flex-1 bg-gray-200 text-gray-700 py-2 rounded hover:bg-gray-300 transition"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default PatientForm;
