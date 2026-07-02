import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend } from "recharts";

interface CurrencyData {
  USD: number;
  EUR: number;
}

export function MoveTypePieChart({ data }: { data: CurrencyData }) {
  const chartData = [
    { name: "USD", value: data.USD },
    { name: "EUR", value: data.EUR },
  ];

  const COLORS = ["#0284c7", "#3b82f6"]; // Curated corporate blues

  return (
    <div className="h-[300px] w-full flex items-center justify-center">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={90}
            paddingAngle={5}
            dataKey="value"
          >
            {chartData.map((_entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{
              background: "#FFF",
              border: "1px solid #E2E8F0",
              borderRadius: "8px",
            }}
          />
          <Legend iconType="circle" layout="horizontal" verticalAlign="bottom" align="center" />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
