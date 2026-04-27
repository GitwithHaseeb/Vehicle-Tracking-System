import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { downloadMonthlyPdfReport, fetchCharts, fetchOverview } from "../services/api";

const colors = ["#10b981", "#3b82f6", "#f97316"];

export const AnalyticsPage = () => {
  const overview = useQuery({ queryKey: ["overview"], queryFn: fetchOverview, refetchInterval: 5000 });
  const charts = useQuery({ queryKey: ["charts"], queryFn: fetchCharts, refetchInterval: 10000 });

  const onDownloadReport = async () => {
    const blob = await downloadMonthlyPdfReport();
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "monthly_report.pdf";
    anchor.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Analytics Dashboard</h2>
        <button onClick={onDownloadReport} className="rounded bg-blue-600 px-3 py-2 text-sm text-white">
          Download Monthly PDF
        </button>
      </div>
      <div className="grid gap-3 md:grid-cols-3">
        <div className="rounded-lg border p-4 dark:border-slate-700">
          <p className="text-sm text-slate-500">Vehicles online</p>
          <p className="text-2xl font-bold">{overview.data?.vehicles_online ?? 0}</p>
        </div>
        <div className="rounded-lg border p-4 dark:border-slate-700">
          <p className="text-sm text-slate-500">Average speed</p>
          <p className="text-2xl font-bold">{(overview.data?.average_speed ?? 0).toFixed(1)} km/h</p>
        </div>
        <div className="rounded-lg border p-4 dark:border-slate-700">
          <p className="text-sm text-slate-500">Active alerts</p>
          <p className="text-2xl font-bold">{overview.data?.active_alerts ?? 0}</p>
        </div>
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="h-72 rounded-lg border p-3 dark:border-slate-700">
          <h3 className="mb-2 font-semibold">Fuel Consumption (7 days)</h3>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={charts.data?.fuel_consumption ?? []}>
              <XAxis dataKey="vehicle" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="fuel" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="h-72 rounded-lg border p-3 dark:border-slate-700">
          <h3 className="mb-2 font-semibold">Distance Per Day</h3>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={charts.data?.distance_per_day ?? []}>
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="distance" fill="#10b981" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="h-72 rounded-lg border p-3 dark:border-slate-700">
        <h3 className="mb-2 font-semibold">Driver Behavior</h3>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={charts.data?.driver_behavior ?? []} dataKey="value" nameKey="name" outerRadius={100} label>
              {(charts.data?.driver_behavior ?? []).map((item, index) => (
                <Cell key={item.name} fill={colors[index % colors.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
