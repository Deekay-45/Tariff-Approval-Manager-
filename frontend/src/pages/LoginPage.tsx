import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { loginSchema, LoginFormValues } from "@/schemas/auth";
import { useAuth } from "@/store/authStore";
import { axiosInstance } from "@/lib/axios";
import { useNavigate } from "react-router-dom";
import { useState } from "react";
import { toast } from "sonner";
import { Eye, EyeOff } from "lucide-react";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [showPassword, setShowPassword] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  });

  const onSubmit = async (values: LoginFormValues) => {
    setIsSubmitting(true);
    try {
      const { data } = await axiosInstance.post("/auth/login", values);
      login(data.access_token, data.user);
      toast.success("Welcome back! Login successful.");
      if (data.user.role === "APPROVER") {
        navigate("/dashboard");
      } else {
        navigate("/contracts");
      }
    } catch (err: any) {
      const detail = err.response?.data?.detail || "Invalid email or password.";
      toast.error(detail);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSeedLogin = (email: string) => {
    setValue("email", email);
    setValue("password", "Password123!");
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950 p-4">
      <div className="w-full max-w-md bg-white dark:bg-slate-900 border rounded-lg shadow-sm p-8">
        <div className="flex flex-col items-center mb-8">
          <div className="bg-primary text-primary-foreground p-3 rounded-xl font-black text-xl mb-3 tracking-widest">
            TAM
          </div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-100">
            Tariff Approval Manager
          </h2>
          <p className="text-sm text-slate-500 mt-1 dark:text-slate-400">
            Sign in to access your dashboard and manage tariffs
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Email Address
            </label>
            <input
              type="email"
              {...register("email")}
              className={`w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white ${
                errors.email ? "border-destructive focus:ring-destructive/20" : ""
              }`}
              placeholder="e.g. user@example.com"
            />
            {errors.email && (
              <span className="text-xs text-destructive mt-1 block">{errors.email.message}</span>
            )}
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Password
            </label>
            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                {...register("password")}
                className={`w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white pr-10 ${
                  errors.password ? "border-destructive focus:ring-destructive/20" : ""
                }`}
                placeholder="••••••••"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-600"
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {errors.password && (
              <span className="text-xs text-destructive mt-1 block">
                {errors.password.message}
              </span>
            )}
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full bg-primary text-primary-foreground font-semibold py-2 rounded-md hover:bg-primary/90 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {isSubmitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-8 border-t pt-6">
          <h4 className="text-xs font-semibold text-slate-400 tracking-wider uppercase mb-3 text-center">
            Demo Users Quick Select
          </h4>
          <div className="flex flex-col gap-2">
            <button
              onClick={() => handleSeedLogin("creator@example.com")}
              className="w-full text-left text-xs px-3 py-2 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 rounded-md border flex justify-between items-center text-slate-600 dark:text-slate-300"
            >
              <span>creator@example.com</span>
              <span className="text-[10px] font-bold uppercase tracking-wider text-blue-600">
                CREATOR
              </span>
            </button>
            <button
              onClick={() => handleSeedLogin("approver@example.com")}
              className="w-full text-left text-xs px-3 py-2 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 rounded-md border flex justify-between items-center text-slate-600 dark:text-slate-300"
            >
              <span>approver@example.com</span>
              <span className="text-[10px] font-bold uppercase tracking-wider text-purple-600">
                APPROVER
              </span>
            </button>
            <button
              onClick={() => handleSeedLogin("viewer@example.com")}
              className="w-full text-left text-xs px-3 py-2 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 rounded-md border flex justify-between items-center text-slate-600 dark:text-slate-300"
            >
              <span>viewer@example.com</span>
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                VIEWER
              </span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
