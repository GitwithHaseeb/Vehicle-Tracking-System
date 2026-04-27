import { type FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { signup } from "../services/api";
import { useAuthStore } from "../store/useAuthStore";
import { useTrackingStore } from "../store/useTrackingStore";

export const SignupPage = () => {
  const navigate = useNavigate();
  const setSession = useAuthStore((s) => s.setSession);
  const resetTracking = useTrackingStore((s) => s.reset);
  const [form, setForm] = useState({
    full_name: "",
    username: "",
    email: "",
    password: "",
    car_number: "",
    vehicle_name: "",
    color: "",
    city: "",
    country: "Pakistan",
    house_no: "",
    block: "",
    area: ""
  });
  const [error, setError] = useState("");

  const onChange = (key: keyof typeof form, value: string) => setForm((prev) => ({ ...prev, [key]: value }));

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    try {
      const data = await signup(form);
      resetTracking();
      setSession(data.access_token, data.user, data.vehicles);
      navigate("/");
    } catch {
      setError("Signup failed. Try a different email/username.");
    }
  };

  return (
    <div className="mx-auto mt-10 max-w-lg rounded-xl bg-white p-6 shadow dark:bg-slate-800">
      <h1 className="text-2xl font-bold">Signup</h1>
      <form onSubmit={onSubmit} className="mt-4 grid gap-3 md:grid-cols-2">
        <input className="rounded border p-2 text-slate-900 md:col-span-2" placeholder="Full name" onChange={(e) => onChange("full_name", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Username" onChange={(e) => onChange("username", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Email" onChange={(e) => onChange("email", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Password" type="password" onChange={(e) => onChange("password", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Car number" onChange={(e) => onChange("car_number", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Vehicle name" onChange={(e) => onChange("vehicle_name", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Vehicle color" onChange={(e) => onChange("color", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="City" onChange={(e) => onChange("city", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Country" value={form.country} onChange={(e) => onChange("country", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="House No" onChange={(e) => onChange("house_no", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900" placeholder="Block" onChange={(e) => onChange("block", e.target.value)} required />
        <input className="rounded border p-2 text-slate-900 md:col-span-2" placeholder="Area / Locality" onChange={(e) => onChange("area", e.target.value)} required />
        {error && <p className="text-sm text-red-500 md:col-span-2">{error}</p>}
        <button className="rounded bg-blue-600 py-2 text-white md:col-span-2">Create account</button>
      </form>
      <p className="mt-4 text-sm">
        Already have an account? <Link to="/login" className="text-blue-600">Login</Link>
      </p>
    </div>
  );
};
