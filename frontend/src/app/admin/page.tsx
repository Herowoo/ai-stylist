"use client";

import { useState, useEffect } from "react";
import { Sparkles, ArrowLeft, Plus, Edit3, Trash2, X, Check } from "lucide-react";
import Link from "next/link";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/components/ui/toast";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api/v1";

interface HairAsset {
  id: string;
  name: string;
  category: string;
  gender: string;
  tags: string[];
  compatible_face_shapes: string[];
}

interface OutfitAsset {
  id: string;
  name: string;
  category: string;
  gender: string;
  tags: string[];
  style_tags: string[];
  season_tags: string[];
  occasion_tags: string[];
}

const HAIR_CATEGORIES = ["short", "medium", "long"];
const OUTFIT_CATEGORIES = ["top", "bottom", "dress", "outer", "full_body"];
const FACE_SHAPES = ["round", "oval", "square", "heart", "diamond"];
const BODY_TYPES = ["hourglass", "pear", "apple", "rectangle", "inverted_triangle"];
const STYLE_TAGS = ["casual", "business", "sport", "sweet", "vintage", "minimalist", "street"];
const SEASONS = ["spring", "summer", "autumn", "winter"];
const OCCASIONS = ["daily", "meeting", "party", "date", "sport"];

export default function AdminPage() {
  const { token, isLoggedIn } = useAuth();
  const { addToast } = useToast();
  const [tab, setTab] = useState<"hair" | "outfit">("hair");

  const [hairs, setHairs] = useState<HairAsset[]>([]);
  const [outfits, setOutfits] = useState<OutfitAsset[]>([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState<Record<string, any>>({});

  // 加载数据
  const loadData = async () => {
    try {
      const headers = token ? { Authorization: `Bearer ${token}` } : {};
      const [hairRes, outfitRes] = await Promise.all([
        fetch(`${API}/assets/hair`, { headers }),
        fetch(`${API}/assets/outfit`, { headers }),
      ]);
      if (!hairRes.ok || !outfitRes.ok) throw new Error("接口返回异常");
      setHairs((await hairRes.json()).items || []);
      setOutfits((await outfitRes.json()).items || []);
    } catch (e: any) {
      addToast({ type: "error", title: "加载素材失败", message: e.message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadData(); }, [token]);

  const apiHeaders = (): Record<string, string> => ({
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  });

  // 新建
  const handleCreate = async () => {
    const endpoint = tab === "hair" ? "hair" : "outfit";
    try {
      const res = await fetch(`${API}/admin/${endpoint}`, {
        method: "POST",
        headers: apiHeaders(),
        body: JSON.stringify(formData),
      });
      if (!res.ok) throw new Error((await res.text()) || "创建失败");
      addToast({ type: "success", title: "创建成功" });
      setShowForm(false);
      setFormData({});
      loadData();
    } catch (e: any) {
      addToast({ type: "error", title: "创建失败", message: e.message });
    }
  };

  // 保存编辑
  const handleUpdate = async (id: string) => {
    const endpoint = tab === "hair" ? "hair" : "outfit";
    try {
      const res = await fetch(`${API}/admin/${endpoint}/${id}`, {
        method: "PUT",
        headers: apiHeaders(),
        body: JSON.stringify(formData),
      });
      if (!res.ok) throw new Error((await res.text()) || "保存失败");
      addToast({ type: "success", title: "已保存" });
      setEditing(null);
      setFormData({});
      loadData();
    } catch (e: any) {
      addToast({ type: "error", title: "保存失败", message: e.message });
    }
  };

  // 删除
  const handleDelete = async (id: string, name: string) => {
    if (!confirm(`确定要删除「${name}」吗？`)) return;
    const endpoint = tab === "hair" ? "hair" : "outfit";
    try {
      const res = await fetch(`${API}/admin/${endpoint}/${id}`, {
        method: "DELETE",
        headers: apiHeaders(),
      });
      if (!res.ok) throw new Error("删除失败");
      addToast({ type: "success", title: "已删除", message: `「${name}」已删除` });
      loadData();
    } catch (e: any) {
      addToast({ type: "error", title: "删除失败", message: e.message });
    }
  };

  // 开始编辑
  const startEdit = (item: any) => {
    setFormData({ ...item });
    setEditing(item.id);
    setShowForm(false);
  };

  const startCreate = () => {
    setFormData({
      name: "", category: tab === "hair" ? "medium" : "top", gender: "female",
      tags: [], compatible_face_shapes: [],
      style_tags: [], season_tags: [], occasion_tags: [],
    });
    setShowForm(true);
    setEditing(null);
  };

  if (!isLoggedIn) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-center">
          <p className="mb-4 text-gray-500">请先登录后再管理素材</p>
          <Link href="/login" className="text-brand-500 underline">去登录</Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="sticky top-0 z-10 border-b bg-white shadow-sm">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <Link href="/tryon" className="flex items-center gap-2 text-gray-600 hover:text-gray-900">
            <ArrowLeft className="h-5 w-5" />
            <span className="text-sm font-medium">返回试穿</span>
          </Link>
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-brand-500" />
            <span className="font-semibold">素材管理</span>
          </div>
          <button onClick={startCreate} className="flex items-center gap-1 rounded-xl bg-brand-500 px-3 py-1.5 text-sm font-medium text-white shadow-sm hover:bg-brand-600">
            <Plus className="h-4 w-4" /> 新增
          </button>
        </div>
      </header>

      <div className="mx-auto max-w-5xl px-4 py-6">
        {/* Tab */}
        <div className="mb-4 flex rounded-xl bg-white p-1 shadow-sm">
          {(["hair", "outfit"] as const).map((t) => (
            <button key={t} onClick={() => { setTab(t); setShowForm(false); setEditing(null); }}
              className={`flex-1 rounded-lg px-4 py-2 text-sm font-medium transition ${tab === t ? "bg-brand-500 text-white shadow" : "text-gray-500"}`}>
              {t === "hair" ? "发型素材" : "穿搭素材"} ({t === "hair" ? hairs.length : outfits.length})
            </button>
          ))}
        </div>

        {loading ? (
          <div className="py-20 text-center text-gray-400">加载中…</div>
        ) : (
          <div className="space-y-3">
            {/* 新增表单 */}
            {showForm && (
              <AssetForm data={formData} setData={setFormData}
                tab={tab} onSave={handleCreate} onCancel={() => setShowForm(false)} />
            )}

            {/* 列表 */}
            {(tab === "hair" ? hairs : outfits).map((item) => (
              <div key={item.id}>
                {editing === item.id ? (
                  <AssetForm data={formData} setData={setFormData}
                    tab={tab} onSave={() => handleUpdate(item.id)} onCancel={() => { setEditing(null); setFormData({}); }} />
                ) : (
                  <div className="flex items-center gap-3 rounded-xl bg-white px-4 py-3 shadow-sm">
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-gray-900">{item.name}</p>
                      <p className="text-xs text-gray-400">
                        {tab === "hair"
                          ? (item as HairAsset).category + " | " + ((item as HairAsset).tags || []).join(", ")
                          : (item as OutfitAsset).category + " | " + ((item as OutfitAsset).style_tags || []).join(", ") + " | " + ((item as OutfitAsset).season_tags || []).join("/")}
                      </p>
                    </div>
                    <button onClick={() => startEdit(item)} className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-brand-500">
                      <Edit3 className="h-4 w-4" />
                    </button>
                    <button onClick={() => handleDelete(item.id, item.name)} className="rounded-lg p-2 text-gray-400 hover:bg-red-50 hover:text-red-500">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

// ── 表单组件 ──

function AssetForm({ data, setData, tab, onSave, onCancel }: {
  data: Record<string, any>;
  setData: (d: any) => void;
  tab: "hair" | "outfit";
  onSave: () => void;
  onCancel: () => void;
}) {
  const set = (key: string, val: any) => setData({ ...data, [key]: val });
  const toggle = (key: string, val: string) => {
    const arr: string[] = data[key] || [];
    set(key, arr.includes(val) ? arr.filter((v) => v !== val) : [...arr, val]);
  };

  return (
    <div className="rounded-xl border-2 border-brand-200 bg-brand-50 p-4 shadow-sm">
      <div className="grid grid-cols-2 gap-3">
        {/* 名称 */}
        <div className="col-span-2">
          <label className="block text-xs font-medium text-gray-500">名称</label>
          <input value={data.name || ""} onChange={(e) => set("name", e.target.value)}
            className="mt-1 w-full rounded-lg border px-3 py-1.5 text-sm outline-none focus:border-brand-400" />
        </div>

        {/* 分类 / 性别 */}
        <div>
          <label className="block text-xs font-medium text-gray-500">分类</label>
          <select value={data.category || ""} onChange={(e) => set("category", e.target.value)}
            className="mt-1 w-full rounded-lg border px-3 py-1.5 text-sm outline-none">
            {(tab === "hair" ? HAIR_CATEGORIES : OUTFIT_CATEGORIES).map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-500">性别</label>
          <select value={data.gender || "female"} onChange={(e) => set("gender", e.target.value)}
            className="mt-1 w-full rounded-lg border px-3 py-1.5 text-sm outline-none">
            <option value="female">女</option>
            <option value="male">男</option>
            <option value="unisex">通用</option>
          </select>
        </div>

        {/* 标签 */}
        <div className="col-span-2">
          <label className="block text-xs font-medium text-gray-500">标签（逗号分隔）</label>
          <input value={(data.tags || []).join(", ")} onChange={(e) => set("tags", e.target.value.split(/[,，]\s*/).filter(Boolean))}
            className="mt-1 w-full rounded-lg border px-3 py-1.5 text-sm outline-none focus:border-brand-400" />
        </div>

        {/* 发型专用 */}
        {tab === "hair" && (
          <div className="col-span-2">
            <label className="block text-xs font-medium text-gray-500 mb-1">适配脸型</label>
            <div className="flex flex-wrap gap-1">
              {FACE_SHAPES.map((s) => (
                <button key={s} onClick={() => toggle("compatible_face_shapes", s)}
                  className={`rounded-full px-2.5 py-1 text-xs border transition ${(data.compatible_face_shapes || []).includes(s) ? "bg-brand-100 border-brand-400 text-brand-700" : "bg-white border-gray-200 text-gray-500"}`}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* 穿搭专用 */}
        {tab === "outfit" && (
          <>
            <div className="col-span-2">
              <label className="block text-xs font-medium text-gray-500 mb-1">风格</label>
              <div className="flex flex-wrap gap-1">
                {STYLE_TAGS.map((s) => (
                  <button key={s} onClick={() => toggle("style_tags", s)}
                    className={`rounded-full px-2.5 py-1 text-xs border transition ${(data.style_tags || []).includes(s) ? "bg-brand-100 border-brand-400 text-brand-700" : "bg-white border-gray-200 text-gray-500"}`}>
                    {s}
                  </button>
                ))}
              </div>
            </div>
            <div className="col-span-2">
              <label className="block text-xs font-medium text-gray-500 mb-1">季节</label>
              <div className="flex flex-wrap gap-1">
                {SEASONS.map((s) => (
                  <button key={s} onClick={() => toggle("season_tags", s)}
                    className={`rounded-full px-2.5 py-1 text-xs border transition ${(data.season_tags || []).includes(s) ? "bg-brand-100 border-brand-400 text-brand-700" : "bg-white border-gray-200 text-gray-500"}`}>
                    {s}
                  </button>
                ))}
              </div>
            </div>
            <div className="col-span-2">
              <label className="block text-xs font-medium text-gray-500 mb-1">场合</label>
              <div className="flex flex-wrap gap-1">
                {OCCASIONS.map((o) => (
                  <button key={o} onClick={() => toggle("occasion_tags", o)}
                    className={`rounded-full px-2.5 py-1 text-xs border transition ${(data.occasion_tags || []).includes(o) ? "bg-brand-100 border-brand-400 text-brand-700" : "bg-white border-gray-200 text-gray-500"}`}>
                    {o}
                  </button>
                ))}
              </div>
            </div>
          </>
        )}
      </div>

      {/* 操作按钮 */}
      <div className="mt-3 flex justify-end gap-2">
        <button onClick={onCancel} className="flex items-center gap-1 rounded-lg border bg-white px-3 py-1.5 text-sm text-gray-600 hover:bg-gray-50">
          <X className="h-4 w-4" /> 取消
        </button>
        <button onClick={onSave} className="flex items-center gap-1 rounded-lg bg-brand-500 px-3 py-1.5 text-sm font-medium text-white hover:bg-brand-600">
          <Check className="h-4 w-4" /> 保存
        </button>
      </div>
    </div>
  );
}
