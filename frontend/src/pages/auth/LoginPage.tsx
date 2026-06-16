// src/pages/auth/LoginPage.tsx
import React from "react";
import { useForm } from "react-hook-form";
import { login } from "../../api/auth";
import { useAuthStore } from "../../store/authStore";
import { useNavigate, useLocation } from "react-router-dom";
import { toast } from "react-hot-toast";

type FormValues = { email: string; password: string };

const LoginPage: React.FC = () => {
  const { register, handleSubmit, formState: { errors } } = useForm<FormValues>();
  const setAuth = useAuthStore((s) => s.setAuth);
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as any)?.from?.pathname || "/dashboard";

  const onSubmit = async (data: FormValues) => {
    try {
      const resp = await login(data.email, data.password);
      const { user, accessToken } = resp.data?.data ?? {};
      if (user && accessToken) {
        setAuth(user, accessToken);
        navigate(from, { replace: true });
        toast.success("Logged in");
      }
    } catch (e: any) {
      toast.error(e.response?.data?.message || "Login failed");
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-100">
      <div className="w-full max-w-md space-y-6 rounded-xl bg-white p-8 shadow">
        <h2 className="text-center text-2xl font-bold">Login</h2>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-sm font-medium">Email</label>
            <input
              type="email"
              {...register("email", { required: true })}
              className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            {errors.email && <p className="text-sm text-red-600">Required</p>}
          </div>
          <div>
            <label className="block text-sm font-medium">Password</label>
            <input
              type="password"
              {...register("password", { required: true })}
              className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            {errors.password && <p className="text-sm text-red-600">Required</p>}
          </div>
          <button
            type="submit"
            className="w-full rounded bg-primary-600 px-4 py-2 text-white hover:bg-primary-700"
          >
            Sign In
          </button>
        </form>
        <p className="text-center text-sm">
          Don’t have an account?{' '}
          <a href="/register" className="text-primary-600 hover:underline">
            Register
          </a>
        </p>
      </div>
    </div>
  );
};

export default LoginPage;
