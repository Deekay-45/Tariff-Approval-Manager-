import { ResponsiveContainer, BarChart, CartesianGrid, XAxis, YAxis, Tooltip, Bar } from "recharts";

interface MoveTypeData {
  IMPORT: number;
  EXPORT: number;
  TRANSSHIPMENT: number;
}

export function TariffBarChart({ data }: { data: MoveTypeData }) {
  const chartData = [
    { name: "Import", count: data.IMPORT },
    { name: "Export", count: data.EXPORT },
    { name: "Transshipment", count: data.TRANSSHIPMENT },
  ];

  return (
    <div className="h-[300px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
          <XAxis dataKey="name" stroke="#64748B" fontSize={12} tickLine={false} />
          <YAxis stroke="#64748B" fontSize={12} tickLine={false} axisLine={false} />
          <Tooltip
            contentStyle={{
              background: "#FFF",
              border: "1px solid #E2E8F0",
              borderRadius: "8px",
            }}
          />
          <Bar dataKey="count" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} maxBarSize={50} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
