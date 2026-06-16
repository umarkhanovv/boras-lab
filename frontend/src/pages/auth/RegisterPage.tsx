// src/pages/auth/RegisterPage.tsx
import React from "react";
import { useForm } from "react-hook-form";
import { register as registerUser } from "../../api/auth";
import { useAuthStore } from "../../store/authStore";
import { useNavigate } from "react-router-dom";
import { toast } from "react-hot-toast";

type FormValues = {
  email: string;
  password: string;
  confirmPassword: string;
  role: "STUDENT" | "OWNER";
};

const RegisterPage: React.FC = () => {
  const { register, handleSubmit, watch, formState: { errors } } = useForm<FormValues>();
  const setAuth = useAuthStore((s) => s.setAuth);
  const navigate = useNavigate();

  const onSubmit = async (data: FormValues) => {
    if (data.password !== data.confirmPassword) {
      toast.error("Passwords do not match");
      return;
    }
    try {
      const resp = await registerUser(data.email, data.password, data.role);
      const { user, accessToken } = resp.data?.data ?? {};
      if (user && accessToken) {
        setAuth(user, accessToken);
        toast.success("Account created");
        navigate("/dashboard", { replace: true });
      }
    } catch (e: any) {
      toast.error(e.response?.data?.message || "Registration failed");
    }
  };

  const role = watch("role", "STUDENT");

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-100">
      <div className="w-full max-w-md space-y-6 rounded-xl bg-white p-8 shadow">
        <h2 className="text-center text-2xl font-bold">Register</h2>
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
              {...register("password", { required: true, minLength: 6 })}
              className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            {errors.password && <p className="text-sm text-red-600">6+ chars required</p>}
          </div>
          <div>
            <label className="block text-sm font-medium">Confirm Password</label>
            <input
              type="password"
              {...register("confirmPassword", { required: true })}
              className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            {errors.confirmPassword && <p className="text-sm text-red-600">Required</p>}
          </div>
          <div className="flex space-x-4">
            <label className="flex items-center">
              <input
                type="radio"
                value="STUDENT"
                {...register("role", { required: true })}
                defaultChecked={role === "STUDENT"}
                className="mr-2"
              />
              Student
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                value="OWNER"
                {...register("role", { required: true })}
                className="mr-2"
              />
              Owner
            </label>
          </div>
          {errors.role && <p className="text-sm text-red-600">Select a role</p>}
          <button
            type="submit"
            className="w-full rounded bg-primary-600 px-4 py-2 text-white hover:bg-primary-700"
          >
            Register
          </button>
        </form>
        <p className="text-center text-sm">
          Already have an account?{' '}
          <a href="/login" className="text-primary-600 hover:underline">
            Login
          </a>
        </p>
      </div>
    </div>
  );
};

export default RegisterPage;
