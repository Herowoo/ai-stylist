"use client";

import { useState } from "react";
import { Sparkles, ArrowLeft, Eye, EyeOff } from "lucide-react";
import Link from "next/link";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/components/ui/toast";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api/v1";

export default function LoginPage() {
  const { login } = useAuth();
  const { addToast } = useToast();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPwd, setShowPwd] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (!email || !password) {
      setError("请填写邮箱和密码");
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`${API}/users/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "登录失败");
      const userRes = await fetch(`${API}/users/me`, {
        headers: { Authorization: `Bearer ${data.access_token}` },
      });
      const userData = await userRes.json();
      login(data.access_token, userData);
      addToast({ type: "success", title: "登录成功", message: `欢迎回来，${userData.nickname || ""}！` });
      setTimeout(() => { window.location.href = "/tryon"; }, 500);
    } catch (err: any) {
      setError(err.message);
      addToast({ type: "error", title: "登录失败", message: err.message });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-gray-50 to-white px-4">
      <Link href="/" className="absolute left-4 top-4 text-gray-600 hover:text-gray-900">
        <ArrowLeft className="h-5 w-5" />
      </Link>

      <div className="mb-6 flex items-center gap-2">
        <Sparkles className="h-6 w-6 text-brand-500" />
        <span className="text-xl font-bold">AI Stylist</span>
      </div>

      <h1 className="mb-6 text-2xl font-bold text-gray-900">登录</h1>

      <form onSubmit={handleSubmit} className="w-full max-w-sm space-y-4">
        <div>
          <label className="mb-1 block text-sm font-medium text-gray-600">邮箱</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="请输入邮箱"
            className="w-full rounded-xl border border-gray-300 px-4 py-2.5 outline-none focus:border-brand-400"
            required
          />
        </div>

        <div>
          <label className="mb-1 block text-sm font-medium text-gray-600">密码</label>
          <div className="relative">
            <input
              type={showPwd ? "text" : "password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="请输入密码"
              className="w-full rounded-xl border border-gray-300 px-4 py-2.5 pr-10 outline-none focus:border-brand-400"
              required
            />
            <button
              type="button"
              onClick={() => setShowPwd(!showPwd)}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400"
            >
              {showPwd ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {error && <p className="text-sm text-red-500">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-xl bg-gradient-to-r from-brand-500 to-purple-600 px-6 py-3 font-semibold text-white shadow-lg transition hover:opacity-90 disabled:opacity-60"
        >
          {loading ? "登录中…" : "登录"}
        </button>

        <p className="text-center text-sm text-gray-400">
          还没有账号？<Link href="/register" className="text-brand-500 hover:underline">去注册</Link>
        </p>
      </form>
    </div>
  );
}
