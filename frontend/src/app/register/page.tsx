"use client";

import { useState, useMemo } from "react";
import { Sparkles, ArrowLeft, Eye, EyeOff, Check, X } from "lucide-react";
import Link from "next/link";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/components/ui/toast";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api/v1";

// ── 密码强度检查 ──

interface PasswordCheck {
  label: string;
  check: (pwd: string) => boolean;
}

const CHECKS: PasswordCheck[] = [
  { label: "至少 8 位", check: (p) => p.length >= 8 },
  { label: "包含大写字母", check: (p) => /[A-Z]/.test(p) },
  { label: "包含小写字母", check: (p) => /[a-z]/.test(p) },
  { label: "包含数字", check: (p) => /\d/.test(p) },
  { label: "包含特殊字符 (!@#$% 等)", check: (p) => /[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\;'/~`]/.test(p) },
];

function getPasswordStrength(pwd: string): { score: number; label: string; color: string; bg: string } {
  if (!pwd) return { score: 0, label: "", color: "", bg: "bg-gray-200" };
  const passed = CHECKS.filter((c) => c.check(pwd)).length;
  if (passed <= 2) return { score: 25, label: "弱", color: "text-red-500", bg: "bg-red-400" };
  if (passed <= 3) return { score: 50, label: "中等", color: "text-amber-500", bg: "bg-amber-400" };
  if (passed <= 4) return { score: 75, label: "强", color: "text-blue-500", bg: "bg-blue-400" };
  return { score: 100, label: "非常强", color: "text-green-500", bg: "bg-green-400" };
}

export default function RegisterPage() {
  const { login } = useAuth();
  const { addToast } = useToast();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [nickname, setNickname] = useState("");
  const [showPwd, setShowPwd] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const strength = useMemo(() => getPasswordStrength(password), [password]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (!email) { setError("请填写邮箱"); return; }
    if (strength.score < 100) {
      setError("密码不满足所有安全要求，请检查下方的条件列表");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API}/users/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, nickname: nickname || undefined }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "注册失败");
      login(data.access_token, { id: data.user_id, nickname: data.nickname });
      addToast({ type: "success", title: "注册成功", message: "欢迎加入 AI Stylist！" });
      setTimeout(() => { window.location.href = "/tryon"; }, 500);
    } catch (err: any) {
      setError(err.message);
      addToast({ type: "error", title: "注册失败", message: err.message });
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

      <h1 className="mb-6 text-2xl font-bold text-gray-900">创建账号</h1>

      <form onSubmit={handleSubmit} className="w-full max-w-sm space-y-4">
        {/* 邮箱 */}
        <div>
          <label className="mb-1 block text-sm font-medium text-gray-600">邮箱</label>
          <input
            type="email" value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="请输入邮箱"
            className="w-full rounded-xl border border-gray-300 px-4 py-2.5 outline-none focus:border-brand-400"
            required
          />
        </div>

        {/* 昵称 */}
        <div>
          <label className="mb-1 block text-sm font-medium text-gray-600">昵称（可选）</label>
          <input
            type="text" value={nickname}
            onChange={(e) => setNickname(e.target.value)}
            placeholder="给自己取个名字"
            className="w-full rounded-xl border border-gray-300 px-4 py-2.5 outline-none focus:border-brand-400"
          />
        </div>

        {/* 密码 */}
        <div>
          <label className="mb-1 block text-sm font-medium text-gray-600">密码</label>
          <div className="relative">
            <input
              type={showPwd ? "text" : "password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="至少 8 位，包含大小写字母、数字和特殊字符"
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

          {/* 强度条 */}
          {password && (
            <div className="mt-2">
              <div className="h-1.5 w-full overflow-hidden rounded-full bg-gray-200">
                <div
                  className={`h-full rounded-full transition-all ${strength.bg}`}
                  style={{ width: `${strength.score}%` }}
                />
              </div>
              <p className={`mt-1 text-xs ${strength.color}`}>
                密码强度：{strength.label}
              </p>
            </div>
          )}

          {/* 检查项列表 */}
          <div className="mt-2 space-y-1">
            {CHECKS.map((c) => {
              const ok = c.check(password);
              return (
                <div key={c.label} className="flex items-center gap-1.5 text-xs">
                  {ok ? (
                    <Check className="h-3.5 w-3.5 text-green-500" />
                  ) : (
                    <X className="h-3.5 w-3.5 text-gray-300" />
                  )}
                  <span className={ok ? "text-green-600" : "text-gray-400"}>{c.label}</span>
                </div>
              );
            })}
          </div>
        </div>

        {error && <p className="text-sm text-red-500">{error}</p>}

        <button
          type="submit"
          disabled={loading || strength.score < 100}
          className="w-full rounded-xl bg-gradient-to-r from-brand-500 to-purple-600 px-6 py-3 font-semibold text-white shadow-lg transition hover:opacity-90 disabled:opacity-40"
        >
          {loading ? "注册中…" : "注册"}
        </button>

        <p className="text-center text-sm text-gray-400">
          已有账号？<Link href="/login" className="text-brand-500 hover:underline">去登录</Link>
        </p>
      </form>
    </div>
  );
}
